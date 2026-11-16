# FastAPI RAG Backend Application

A robust, production-ready Python **FastAPI** backend conversion of the Laravel RAG (Retrieval-Augmented Generation) application, powered by **PostgreSQL (pgvector)** and **Ollama**.

---

## 📑 Table of Contents

- [Overview](#overview)
- [Architecture & Folder Structure](#architecture--folder-structure)
- [Laravel to FastAPI Component Mapping](#laravel-to-fastapi-component-mapping)
- [Interactive Swagger UI (`/docs`)](#interactive-swagger-ui-docs)
- [Requirements](#requirements)
- [Quick Start Guide](#quick-start-guide)
  - [1. Environment Setup](#1-environment-setup)
  - [2. Install Dependencies](#2-install-dependencies)
  - [3. Configure Environment Variables](#3-configure-environment-variables)
  - [4. Start PostgreSQL with pgvector](#4-start-postgresql-with-pgvector)
  - [5. Start Ollama and Download Models](#5-start-ollama-and-download-models)
  - [6. Run the FastAPI Application](#6-run-the-fastapi-application)
- [API Endpoints Reference](#api-endpoints-reference)
- [Running with Docker Compose](#running-with-docker-compose)
- [Running Tests](#running-tests)

---

## Overview

This backend provides semantic document search and question answering using local AI models:

1. **Upload & Extract:** Upload PDF documents via API, extract text automatically.
2. **Chunking:** Text is split using a sliding window (1,000 characters with 200-character overlap).
3. **Embeddings:** Vector embeddings (768 dimensions) are generated locally via Ollama's `nomic-embed-text`.
4. **Vector Storage:** Chunks and vector embeddings are stored in PostgreSQL using the `pgvector` extension.
5. **Semantic Retrieval:** User questions are converted to embeddings and matched against document chunks via cosine similarity (`>= 0.4`).
6. **AI Response:** Ollama's `qwen3.5:9b` LLM synthesizes an accurate answer grounded strictly in the retrieved context.

---

## Architecture & Folder Structure

```text
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                     # FastAPI app factory, CORS, lifespan, OpenAPI config
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py               # Pydantic Settings (.env configuration)
│   │   ├── database.py             # SQLAlchemy engine, session maker, get_db dependency
│   │   └── exceptions.py           # Custom exceptions & API error handlers
│   ├── models/
│   │   ├── __init__.py
│   │   └── document.py             # SQLAlchemy Document model with pgvector Vector(768)
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── document.py             # Pydantic models for uploads & document info
│   │   └── rag.py                  # Pydantic models for ask requests, answers & health
│   ├── services/
│   │   ├── __init__.py
│   │   ├── text_extractor.py       # PDF & text file extractor (pypdf)
│   │   ├── text_chunker.py         # Character chunking with overlap
│   │   ├── ollama_service.py       # Ollama API client (embeddings + chat completion)
│   │   └── rag_service.py          # Vector search & RAG question answering pipeline
│   └── api/
│       ├── __init__.py
│       ├── router.py               # API route aggregator (/api)
│       └── endpoints/
│           ├── __init__.py
│           ├── upload.py           # POST /api/upload
│           ├── ask.py              # GET & POST /api/ask
│           ├── documents.py        # GET & DELETE /api/documents
│           └── health.py           # GET /api/health
├── tests/
│   ├── __init__.py
│   ├── test_chunker.py             # Unit tests for chunking logic
│   ├── test_extractor.py           # Unit tests for file text extraction
│   └── test_rag_service.py         # Unit tests for RAG pipeline
├── .env                            # Active environment configuration
├── .env.example                    # Environment configuration template
├── .gitignore                      # Python gitignore
├── Dockerfile                      # Container definition for FastAPI
├── docker-compose.yml              # Multi-container orchestration (FastAPI + pgvector)
├── requirements.txt                # Python package dependencies
├── run.py                          # Convenience runner script
└── README.md                       # Documentation
```

---

## Laravel to FastAPI Component Mapping

| Laravel Component | FastAPI Backend Equivalent | Purpose |
| :--- | :--- | :--- |
| `routes/api.php` | `app/api/router.py`, `app/api/endpoints/` | Defines API routes and handlers |
| `DocumentUploadController.php` | `app/api/endpoints/upload.py` | Handles PDF upload, chunking, and vector indexing |
| `DocumentAskController.php` | `app/api/endpoints/ask.py` | Handles question query and RAG response |
| `DocumentAskAgent.php` | `app/services/rag_service.py` | Agent system instructions and similarity search |
| `TextChunker.php` | `app/services/text_chunker.py` | 1000 char / 200 overlap text sliding window |
| `FileTextExtractor.php` | `app/services/text_extractor.py` | Extracts text from PDF files using `pypdf` |
| `Document.php` & Migration | `app/models/document.py` | `documents` table with `embedding vector(768)` |
| `config/ai.php`, `database.php`| `app/core/config.py` | Centralized settings with type validation |

---

## Interactive Swagger UI (`/docs`)

FastAPI provides an automatic, interactive **Swagger UI** for testing all endpoints directly in your browser:

- **Swagger UI:** [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc:** [http://localhost:8000/redoc](http://localhost:8000/redoc)
- **OpenAPI Schema:** [http://localhost:8000/openapi.json](http://localhost:8000/openapi.json)

### Interacting via Swagger UI:

1. Open **[http://localhost:8000/docs](http://localhost:8000/docs)** in your browser.
2. Click on **`POST /api/upload`**:
   - Click **Try it out**.
   - Click **Choose File** and select a PDF file (e.g. document up to 10MB).
   - Click **Execute**.
   - View the response JSON showing indexed chunks:
     ```json
     {
       "message": "Indexed sample.pdf into 12 chunks",
       "filename": "sample.pdf",
       "chunks_count": 12
     }
     ```
3. Click on **`GET /api/ask`** (or **`POST /api/ask`**):
   - Click **Try it out**.
   - Enter your question, e.g., `What is this document about?`.
   - Click **Execute**.
   - View the response JSON with the generated answer and retrieved chunks:
     ```json
     {
       "answer": "The document discusses...",
       "retrieved_chunks": [
         {
           "id": 1,
           "source_file": "sample.pdf",
           "chunk_index": 0,
           "content": "...",
           "similarity": 0.8245
         }
       ]
     }
     ```
4. Click on **`GET /api/documents`**:
   - Lists all indexed files and chunk counts.
5. Click on **`GET /api/health`**:
   - Checks connection status to PostgreSQL, pgvector extension, and Ollama models.

---

## Requirements

- **Python 3.10+** (Python 3.12 recommended)
- **PostgreSQL 15+** with the **pgvector** extension installed
- **Ollama** installed and running locally
- Required Ollama models:
  ```bash
  ollama pull nomic-embed-text
  ollama pull qwen3.5:9b
  ```

---

## Quick Start Guide

### 1. Environment Setup

From the repository root, change directory into `backend`:

```bash
cd backend
```

Create and activate a Python virtual environment:

```bash
# On Linux / macOS:
python3 -m venv .venv
source .venv/bin/activate

# On Windows PowerShell:
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

The default `.env` file is pre-configured. To modify settings:

```bash
cp .env.example .env
```

Key environment parameters:

| Variable | Default Value | Description |
| :--- | :--- | :--- |
| `DB_HOST` | `127.0.0.1` | PostgreSQL database host |
| `DB_PORT` | `5433` | PostgreSQL port (matches project docker-compose) |
| `DB_DATABASE` | `rag_app` | PostgreSQL database name |
| `DB_USERNAME` | `root` | Database username |
| `DB_PASSWORD` | `secret` | Database password |
| `OLLAMA_URL` | `http://localhost:11434` | Ollama service base URL |
| `OLLAMA_EMBED_MODEL`| `nomic-embed-text` | 768-dim embedding model |
| `OLLAMA_TEXT_MODEL` | `qwen3.5:9b` | LLM model for answering |
| `CHUNK_SIZE` | `1000` | Character chunk size |
| `CHUNK_OVERLAP` | `200` | Character overlap between chunks |
| `SIMILARITY_THRESHOLD`| `0.4` | Cosine similarity threshold |

### 4. Start PostgreSQL with pgvector

You can start the PostgreSQL container with pgvector using Docker:

```bash
# From repository root:
docker compose up -d
```

*(Note: The database container exposes port `5433` mapped to internal PostgreSQL `5432`)*

### 5. Start Ollama and Download Models

Ensure Ollama is running (`http://localhost:11434`), then pull the models:

```bash
ollama pull nomic-embed-text
ollama pull qwen3.5:9b
```

### 6. Run the FastAPI Application

Start the development server using either `run.py` or `uvicorn`:

```bash
python run.py
```

Or directly via Uvicorn:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The application will start at:
- **Server:** `http://localhost:8000`
- **Swagger UI:** `http://localhost:8000/docs`

---

## API Endpoints Reference

### 1. Upload Document

- **Method:** `POST`
- **Path:** `/api/upload` (also aliased at `/upload`)
- **Body:** `multipart/form-data` with field `file` (PDF file)
- **Response:**
  ```json
  {
    "message": "Indexed sample.pdf into 12 chunks",
    "filename": "sample.pdf",
    "chunks_count": 12
  }
  ```

### 2. Ask Question (GET)

- **Method:** `GET`
- **Path:** `/api/ask?question=What%20is%20this%20document%20about?`
- **Response:**
  ```json
  {
    "answer": "The answer based on the relevant document content."
  }
  ```

### 3. Ask Question (POST)

- **Method:** `POST`
- **Path:** `/api/ask`
- **Headers:** `Content-Type: application/json`
- **Body:**
  ```json
  {
    "question": "What is this document about?"
  }
  ```

### 4. List Documents

- **Method:** `GET`
- **Path:** `/api/documents`
- **Response:**
  ```json
  [
    {
      "source_file": "sample.pdf",
      "total_chunks": 12,
      "first_indexed_at": "2026-11-16T10:00:00"
    }
  ]
  ```

### 5. Delete Document

- **Method:** `DELETE`
- **Path:** `/api/documents/{source_file}`
- **Response:**
  ```json
  {
    "message": "Successfully deleted all chunks for 'sample.pdf'.",
    "deleted_chunks": 12
  }
  ```

### 6. Health Check

- **Method:** `GET`
- **Path:** `/api/health`
- **Response:**
  ```json
  {
    "status": "healthy",
    "database": "connected",
    "pgvector": "enabled (v0.8.0)",
    "ollama": "connected",
    "embedding_model": "nomic-embed-text",
    "text_model": "qwen3.5:9b"
  }
  ```

---

## Running with Docker Compose

To run the entire FastAPI backend along with PostgreSQL and pgvector inside Docker:

```bash
cd backend
docker compose up --build -d
```

The FastAPI application will be accessible at `http://localhost:8000/docs`.

---

## Running Tests

Run the test suite using `pytest`:

```bash
pytest backend/tests/ -v
```
