from app.core.config import settings

try:
    from sqlalchemy import Column, BigInteger, String, Integer, Text, DateTime, func
    from pgvector.sqlalchemy import Vector
    from app.core.database import Base

    class Document(Base):
        """
        SQLAlchemy model representing the 'documents' table.
        Stores extracted text chunks and their 768-dimensional pgvector embeddings.
        Fully compatible with the Laravel RAG application migration schema.
        """
        __tablename__ = "documents"

        id = Column(BigInteger, primary_key=True, index=True, autoincrement=True)
        source_file = Column(String(255), nullable=False, index=True)
        chunk_index = Column(Integer, nullable=False)
        content = Column(Text, nullable=False)
        embedding = Column(Vector(settings.EMBEDDING_DIMENSIONS), nullable=False)
        created_at = Column(DateTime, server_default=func.now(), nullable=True)
        updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=True)

        def __repr__(self) -> str:
            return f"<Document id={self.id} file='{self.source_file}' chunk={self.chunk_index}>"

except ImportError:
    class Document:  # type: ignore
        """Fallback representation when running without SQLAlchemy installed."""
        def __init__(self, source_file: str, chunk_index: int, content: str, embedding=None, id=None):
            self.id = id
            self.source_file = source_file
            self.chunk_index = chunk_index
            self.content = content
            self.embedding = embedding
