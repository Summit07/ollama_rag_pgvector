import logging
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.database import get_db
from app.models.document import Document
from app.schemas.document import DocumentUploadResponse
from app.services.ollama_service import ollama_service
from app.services.text_chunker import TextChunker
from app.services.text_extractor import FileTextExtractor

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_200_OK,
    summary="Upload and Index PDF Document",
    description=(
        "Upload a PDF file (up to 10MB). The document text is extracted, "
        "split into overlapping chunks (1000 chars, 200 overlap), embedded via "
        "Ollama's nomic-embed-text model, and stored into PostgreSQL with pgvector."
    ),
    responses={
        200: {
            "description": "Document successfully indexed",
            "content": {
                "application/json": {
                    "example": {"message": "Indexed sample.pdf into 12 chunks", "filename": "sample.pdf", "chunks_count": 12}
                }
            },
        },
        422: {
            "description": "No extractable text found in the document",
            "content": {
                "application/json": {
                    "example": {"message": "No extractable text found."}
                }
            },
        },
        400: {
            "description": "Invalid file type or size exceeds limit",
            "content": {
                "application/json": {
                    "example": {"message": "Only PDF files are supported."}
                }
            },
        },
    },
)
async def upload_document(
    file: UploadFile = File(..., description="PDF document file"),
    db: Session = Depends(get_db),
):
    filename = file.filename or "uploaded_document.pdf"
    lower_name = filename.lower()

    # Validate file type (matching Laravel's mimes:pdf rule)
    if not (lower_name.endswith(".pdf") or file.content_type == "application/pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The file field must be a file of type: pdf.",
        )

    # Read file content and check size limit (10MB)
    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    content = await file.read()
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File size exceeds maximum allowed limit of {settings.MAX_UPLOAD_SIZE_MB}MB.",
        )

    # Step 1: Extract text
    text = FileTextExtractor.extract(content, filename)
    if not text or not text.strip():
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"message": "No extractable text found."},
        )

    # Step 2: Split text into overlapping chunks
    chunks = TextChunker.chunk(
        text,
        chunk_size=settings.CHUNK_SIZE,
        overlap=settings.CHUNK_OVERLAP,
    )
    if not chunks:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={"message": "No extractable text found!"},
        )

    # Step 3: Generate embeddings via Ollama nomic-embed-text
    embeddings = await ollama_service.generate_embeddings(chunks)

    # Step 4: Persist chunks and vectors to PostgreSQL
    new_docs = []
    for index, chunk_text in enumerate(chunks):
        new_docs.append(
            Document(
                source_file=filename,
                chunk_index=index,
                content=chunk_text,
                embedding=embeddings[index],
            )
        )

    db.add_all(new_docs)
    db.commit()

    logger.info(f"Indexed {filename} into {len(chunks)} chunks.")

    return DocumentUploadResponse(
        message=f"Indexed {filename} into {len(chunks)} chunks",
        filename=filename,
        chunks_count=len(chunks),
    )
