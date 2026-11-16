from fastapi import APIRouter, Depends, status
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.database import get_db
from app.schemas.rag import HealthResponse
from app.services.ollama_service import ollama_service

router = APIRouter()


@router.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Health Check",
    description="Check the connectivity status of PostgreSQL, pgvector extension, and Ollama AI service.",
)
async def health_check(db: Session = Depends(get_db)):
    db_status = "unhealthy"
    pgvector_status = "unavailable"

    # Test DB and pgvector
    try:
        db.execute(text("SELECT 1;"))
        db_status = "connected"

        ext_result = db.execute(
            text("SELECT extversion FROM pg_extension WHERE extname = 'vector';")
        ).scalar()
        if ext_result:
            pgvector_status = f"enabled (v{ext_result})"
        else:
            pgvector_status = "not installed"
    except Exception as e:
        db_status = f"error: {e}"

    # Test Ollama
    ollama_info = await ollama_service.check_health()
    if ollama_info.get("online"):
        ollama_status = "connected"
        if not ollama_info.get("embed_model_present"):
            ollama_status += f" (warning: {settings.OLLAMA_EMBED_MODEL} not found)"
        if not ollama_info.get("text_model_present"):
            ollama_status += f" (warning: {settings.OLLAMA_TEXT_MODEL} not found)"
    else:
        ollama_status = f"unreachable ({ollama_info.get('error', 'offline')})"

    overall = "healthy" if db_status == "connected" and "connected" in ollama_status else "degraded"

    return HealthResponse(
        status=overall,
        database=db_status,
        pgvector=pgvector_status,
        ollama=ollama_status,
        embedding_model=settings.OLLAMA_EMBED_MODEL,
        text_model=settings.OLLAMA_TEXT_MODEL,
    )
