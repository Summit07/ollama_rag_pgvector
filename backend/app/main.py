import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from app.api.router import api_router
from app.core.config import settings
from app.core.database import init_db
from app.core.exceptions import AppException, app_exception_handler

logging.basicConfig(
    level=logging.INFO if settings.DEBUG else logging.WARNING,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("rag_app")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context manager for startup and shutdown events."""
    logger.info("Starting FastAPI RAG Application...")
    init_db()
    logger.info("Application startup complete. Swagger docs available at /docs")
    yield
    logger.info("Shutting down FastAPI RAG Application...")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
# 🚀 Local RAG Application Backend (FastAPI + PostgreSQL pgvector + Ollama)

This is the Python **FastAPI** backend conversion of the Laravel RAG application.

### Key Capabilities:
- **PDF Upload & Text Extraction:** Extracts text from uploaded PDF documents.
- **Text Chunking:** Splits document text into overlapping chunks (1000 chars, 200 overlap).
- **Vector Embeddings:** Uses Ollama's `nomic-embed-text` model (768 dimensions).
- **Vector Storage:** Stores chunk vectors directly in PostgreSQL using `pgvector`.
- **Semantic Vector Search:** Retrieves the most relevant passages based on cosine similarity threshold (0.4).
- **AI Agent Answering:** Uses Ollama's `qwen3.5:9b` model with system instructions to answer questions strictly from retrieved context.

### Interactive Swagger UI:
- Use the **Try it out** button on any endpoint below to test uploads or questions directly!
    """,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
    contact={
        "name": "RAG Backend API",
    },
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register custom exception handlers
app.add_exception_handler(AppException, app_exception_handler)

# Include primary API routes under /api
app.include_router(api_router, prefix=settings.API_PREFIX)

# Also include routes at root for flexibility (/upload, /ask)
app.include_router(api_router, prefix="", include_in_schema=False)


@app.get("/", include_in_schema=False)
def root():
    """Redirect root to Swagger UI documentation."""
    return RedirectResponse(url="/docs")
