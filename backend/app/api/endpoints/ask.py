import logging
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.schemas.rag import AskRequest, AskResponse
from app.services.rag_service import rag_service

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get(
    "/ask",
    response_model=AskResponse,
    status_code=status.HTTP_200_OK,
    summary="Ask Question (GET)",
    description=(
        "Submit a question about indexed documents via query parameter. "
        "Performs semantic similarity search with pgvector and generates "
        "an answer using Ollama's qwen3.5:4b model."
    ),
    responses={
        200: {
            "description": "AI answer generated from retrieved document content",
            "content": {
                "application/json": {
                    "example": {
                        "answer": "The answer based on the relevant document content.",
                        "retrieved_chunks": [
                            {
                                "id": 1,
                                "source_file": "example.pdf",
                                "chunk_index": 0,
                                "content": "Sample text chunk from the document...",
                                "similarity": 0.8521,
                            }
                        ],
                    }
                }
            },
        }
    },
)
async def ask_question_get(
    question: str = Query(
        ...,
        min_length=3,
        max_length=500,
        description="The question to ask about the uploaded document(s)",
        example="What is this document about?",
    ),
    db: Session = Depends(get_db),
):
    answer, chunks = await rag_service.answer_question(question=question, db=db)
    return AskResponse(answer=answer, retrieved_chunks=chunks)


@router.post(
    "/ask",
    response_model=AskResponse,
    status_code=status.HTTP_200_OK,
    summary="Ask Question (POST with JSON)",
    description=(
        "Submit a question via JSON payload body. "
        "Ideal for Swagger UI interactive testing and API integrations."
    ),
    responses={
        200: {
            "description": "AI answer generated from retrieved document content",
            "content": {
                "application/json": {
                    "example": {
                        "answer": "The answer based on the relevant document content."
                    }
                }
            },
        }
    },
)
async def ask_question_post(
    request: AskRequest,
    db: Session = Depends(get_db),
):
    answer, chunks = await rag_service.answer_question(question=request.question, db=db)
    return AskResponse(answer=answer, retrieved_chunks=chunks)
