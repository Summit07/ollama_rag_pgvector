from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.document import Document
from app.schemas.document import DocumentChunkResponse, DocumentDeleteResponse, DocumentSummary

router = APIRouter()


@router.get(
    "/documents",
    response_model=List[DocumentSummary],
    status_code=status.HTTP_200_OK,
    summary="List Indexed Documents",
    description="Retrieve a list of all indexed documents with their total chunk count.",
)
def list_documents(db: Session = Depends(get_db)):
    results = (
        db.query(
            Document.source_file,
            func.count(Document.id).label("total_chunks"),
            func.min(Document.created_at).label("first_indexed_at"),
        )
        .group_by(Document.source_file)
        .order_by(Document.source_file.asc())
        .all()
    )

    return [
        DocumentSummary(
            source_file=r.source_file,
            total_chunks=r.total_chunks,
            first_indexed_at=r.first_indexed_at,
        )
        for r in results
    ]


@router.get(
    "/documents/{source_file}/chunks",
    response_model=List[DocumentChunkResponse],
    status_code=status.HTTP_200_OK,
    summary="Get Document Chunks",
    description="Retrieve all text chunks and metadata for a specific document.",
)
def get_document_chunks(source_file: str, db: Session = Depends(get_db)):
    chunks = (
        db.query(Document)
        .filter(Document.source_file == source_file)
        .order_by(Document.chunk_index.asc())
        .all()
    )
    if not chunks:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No chunks found for document '{source_file}'.",
        )
    return chunks


@router.delete(
    "/documents/{source_file}",
    response_model=DocumentDeleteResponse,
    status_code=status.HTTP_200_OK,
    summary="Delete Document",
    description="Delete all indexed chunks and embeddings for a given document filename.",
)
def delete_document(source_file: str, db: Session = Depends(get_db)):
    deleted = (
        db.query(Document)
        .filter(Document.source_file == source_file)
        .delete(synchronize_session=False)
    )
    db.commit()

    if deleted == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Document '{source_file}' not found.",
        )

    return DocumentDeleteResponse(
        message=f"Successfully deleted all chunks for '{source_file}'.",
        deleted_chunks=deleted,
    )
