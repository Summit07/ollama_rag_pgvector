from typing import List, Optional

try:
    from pydantic import BaseModel, Field
except ImportError:
    class BaseModel:  # type: ignore
        def __init__(self, **kwargs):
            for k, v in kwargs.items():
                setattr(self, k, v)

    def Field(default=..., **kwargs):  # type: ignore
        return default


class AskRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=3,
        max_length=500,
        example="What is this document about?",
        description="The question to ask about the indexed documents.",
    )


class RetrievedChunk(BaseModel):
    id: int
    source_file: str
    chunk_index: int
    content: str
    similarity: float = Field(..., description="Cosine similarity score (between 0.0 and 1.0)")


class AskResponse(BaseModel):
    answer: str = Field(
        ...,
        example="The answer based on the relevant document content.",
        description="Generated answer from the AI model.",
    )
    retrieved_chunks: Optional[List[RetrievedChunk]] = Field(
        default=None,
        description="List of relevant document chunks used to synthesize the answer.",
    )


class HealthResponse(BaseModel):
    status: str
    database: str
    pgvector: str
    ollama: str
    embedding_model: str
    text_model: str
