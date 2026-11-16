from fastapi import APIRouter
from app.api.endpoints import ask, documents, health, upload

api_router = APIRouter()

api_router.include_router(upload.router, tags=["Documents & Ingestion"])
api_router.include_router(ask.router, tags=["RAG & Question Answering"])
api_router.include_router(documents.router, tags=["Documents & Ingestion"])
api_router.include_router(health.router, tags=["System & Health"])
