import unittest
from unittest.mock import AsyncMock, MagicMock
from app.services.rag_service import AGENT_INSTRUCTIONS, RAGService


class TestRAGService(unittest.IsolatedAsyncioTestCase):
    async def test_instructions_match_laravel_agent(self):
        expected = (
            "Answer questions using only information found via the document search tool. "
            "If the search doesn't return anything relevant, say you don't know."
        )
        self.assertEqual(AGENT_INSTRUCTIONS, expected)

    async def test_answer_question_no_chunks(self):
        mock_ollama = MagicMock()
        mock_ollama.generate_embedding = AsyncMock(return_value=[0.1] * 768)

        service = RAGService(ollama=mock_ollama)
        service.search_similar_chunks = AsyncMock(return_value=[])

        mock_db = MagicMock()
        answer, chunks = await service.answer_question("Where is the key?", db=mock_db)

        self.assertEqual(answer, "I don't know based on the uploaded documents.")
        self.assertEqual(chunks, [])

    async def test_answer_question_with_retrieved_chunks(self):
        mock_ollama = MagicMock()
        mock_ollama.generate_embedding = AsyncMock(return_value=[0.1] * 768)
        mock_ollama.generate_chat_response = AsyncMock(
            return_value="The document discusses vector embeddings and RAG."
        )

        service = RAGService(ollama=mock_ollama)

        mock_doc = MagicMock()
        mock_doc.id = 1
        mock_doc.source_file = "guide.pdf"
        mock_doc.chunk_index = 0
        mock_doc.content = "Vector embeddings represent text as numbers in high-dimensional space."

        service.search_similar_chunks = AsyncMock(return_value=[(mock_doc, 0.88)])

        mock_db = MagicMock()
        answer, chunks = await service.answer_question("What is the document about?", db=mock_db)

        self.assertEqual(answer, "The document discusses vector embeddings and RAG.")
        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0].source_file, "guide.pdf")
        self.assertEqual(chunks[0].similarity, 0.88)
