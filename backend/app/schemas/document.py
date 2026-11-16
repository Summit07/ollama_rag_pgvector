from datetime import datetime
from typing import Optional

try:
    from pydantic import BaseModel, Field
    HAS_PYDANTIC = True
except ImportError:
    HAS_PYDANTIC = False

    class BaseModel:  # type: ignore
        def __init__(self, **kwargs):
            for k, v in kwargs.items():
                setattr(self, k, v)

    def Field(default=..., **kwargs):  # type: ignore
        return default


class DocumentUploadResponse(BaseModel):
    message: str = Field(..., example="Indexed example.pdf into 12 chunks")
    filename: Optional[str] = Field(None, example="example.pdf")
    chunks_count: Optional[int] = Field(None, example=12)


class DocumentChunkResponse(BaseModel):
    id: int
    source_file: str
    chunk_index: int
    content: str
    created_at: Optional[datetime] = None

    if HAS_PYDANTIC:
        class Config:
            from_attributes = True


class DocumentSummary(BaseModel):
    source_file: str
    total_chunks: int
    first_indexed_at: Optional[datetime] = None


class DocumentDeleteResponse(BaseModel):
    message: str
    deleted_chunks: int
