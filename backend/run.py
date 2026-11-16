#!/usr/bin/env python3
"""
Convenience entry point to launch the FastAPI server.
Usage:
    python run.py
"""
import uvicorn
from app.core.config import settings

if __name__ == "__main__":
    print(f"Starting {settings.APP_NAME} on http://{settings.HOST}:{settings.PORT}")
    print(f"Swagger Documentation (OpenAPI): http://{settings.HOST}:{settings.PORT}/docs")
    print(f"ReDoc Documentation: http://{settings.HOST}:{settings.PORT}/redoc")
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
