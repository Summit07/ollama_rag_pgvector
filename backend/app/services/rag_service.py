import logging
from typing import Any, List, Tuple
from app.core.config import settings
from app.models.document import Document
from app.schemas.rag import RetrievedChunk
from app.services.ollama_service import ollama_service

try:
    from sqlalchemy.orm import Session
except ImportError:
    Session = Any

logger = logging.getLogger(__name__)

AGENT_INSTRUCTIONS = (
    "Answer the user's question directly and concisely using only the provided context passages. "
    "Do not include any internal monologue, thinking process, or reflection. "
    "If the context does not contain the answer, say you don't know."
)


class RAGService:
    """
    RAG service that performs semantic vector search and answers questions.
    """

    def __init__(self, ollama=None):
        self.ollama = ollama or ollama_service

    async def search_similar_chunks(
        self,
        db: Any,
        query_vector: List[float],
        min_similarity: float = 0.4,
        limit: int = 5,
    ) -> List[Tuple[Any, float]]:
        """
        Perform vector cosine similarity search on the pgvector documents table.
        min_similarity of 0.4 corresponds to cosine_distance <= 0.6.
        """
        max_distance = 1.0 - min_similarity

        # Distance expression using pgvector's cosine_distance method
        distance_expr = Document.embedding.cosine_distance(query_vector)

        results = (
            db.query(Document, (1.0 - distance_expr).label("similarity"))
            .filter(distance_expr <= max_distance)
            .order_by(distance_expr.asc())
            .limit(limit)
            .all()
        )

        return results

    async def answer_question(
        self,
        question: str,
        db: Any,
        min_similarity: float = settings.SIMILARITY_THRESHOLD,
        limit: int = settings.MAX_RETRIEVED_CHUNKS,
    ) -> Tuple[str, List[RetrievedChunk]]:
        """
        Execute RAG workflow:
        1. Embed the user question.
        2. Retrieve most similar chunks from database (cosine similarity >= threshold).
        3. Formulate context and query the LLM.
        4. Return answer and retrieved passages.
        """
        # Step 1: Generate query embedding
        query_vector = await self.ollama.generate_embedding(question)

        # Step 2: Semantic vector search in pgvector
        matched = await self.search_similar_chunks(
            db=db,
            query_vector=query_vector,
            min_similarity=min_similarity,
            limit=limit,
        )

        retrieved_chunks: List[RetrievedChunk] = []
        for doc, similarity in matched:
            retrieved_chunks.append(
                RetrievedChunk(
                    id=doc.id,
                    source_file=doc.source_file,
                    chunk_index=doc.chunk_index,
                    content=doc.content,
                    similarity=round(float(similarity), 4),
                )
            )

        # Step 3: Handle empty search results
        if not retrieved_chunks:
            logger.info("No matching document chunks met the similarity threshold.")
            return "I don't know based on the uploaded documents.", []

        # Step 4: Construct context
        context_sections = []
        for i, chunk in enumerate(retrieved_chunks, 1):
            context_sections.append(
                f"--- Passage {i} (Source: {chunk.source_file}, Chunk: {chunk.chunk_index}) ---\n"
                f"{chunk.content}"
            )

        context_text = "\n\n".join(context_sections)

        user_prompt = (
            f"Context information from uploaded documents:\n\n"
            f"{context_text}\n\n"
            f"User Question: {question}\n\n"
            f"Answer the question using only the context above. If the context does not contain the answer, say you don't know."
        )

        # Step 5: Generate answer via LLM
        answer = await self.ollama.generate_chat_response(
            system_instructions=AGENT_INSTRUCTIONS,
            user_prompt=user_prompt,
        )

        return answer, retrieved_chunks


rag_service = RAGService()
