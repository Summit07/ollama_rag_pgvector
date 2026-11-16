# Full-Stack Local RAG Application
### Python FastAPI + Next.js 16 + PostgreSQL (pgvector) + Local Ollama

An enterprise-grade, locally running **Retrieval-Augmented Generation (RAG)** system. Upload PDF documents, automatically extract and chunk text, generate vector embeddings, store them in PostgreSQL with `pgvector`, and ask questions through an interactive Next.js 16 chat interface with citations and similarity scores.

---

## 📑 Table of Contents

- [System Architecture](#-system-architecture)
- [Project Directory Structure](#-project-directory-structure)
- [End-to-End Application Workflows](#-end-to-end-application-workflows)
  - [1. Document Ingestion & Vector Indexing Workflow](#1-document-ingestion--vector-indexing-workflow)
  - [2. Semantic Retrieval & Question Answering (RAG) Workflow](#2-semantic-retrieval--question-answering-rag-workflow)
  - [3. Frontend Architecture & State Management Workflow](#3-frontend-architecture--state-management-workflow)
  - [4. Document Management & Health Monitoring Workflow](#4-document-management--health-monitoring-workflow)
- [Interactive Swagger & OpenAPI Documentation](#-interactive-swagger--openapi-documentation)
- [Configuration Reference](#-configuration-reference)
- [Quick Start Guide](#-quick-start-guide)
  - [Option A: One-Command Docker Compose (Recommended)](#option-a-one-command-docker-compose-recommended)
  - [Option B: Manual Local Setup](#option-b-manual-local-setup)
- [API Endpoints Reference](#-api-endpoints-reference)
- [Running Backend Tests](#-running-backend-tests)

---

## 🏗️ System Architecture

The following diagram illustrates how the Next.js 16 frontend, FastAPI backend, PostgreSQL pgvector database, and local Ollama models interact:

```mermaid
flowchart TD
    subgraph Client["User Browser"]
        UI["Next.js 16 Frontend\n(React 19 + Tailwind CSS + next-themes)"]
    end

    subgraph Proxy["Next.js Rewrite Proxy"]
        Rewrites["/api/* -> http://127.0.0.1:8000/api/*\n(Eliminates CORS)"]
    end

    subgraph Backend["FastAPI Backend (Port 8000)"]
        API["REST API Router (/api)\n- POST /upload\n- GET & POST /ask\n- GET & DELETE /documents\n- GET /health"]
        Extract["FileTextExtractor\n(pypdf extraction)"]
        Chunk["TextChunker\n(1000 char window, 200 overlap)"]
        RAG["RAGService\n(pgvector Cosine Search & Context Assembly)"]
        OllamaClient["OllamaService\n(Embeddings & Chat Completions)"]
        DBEngine["SQLAlchemy ORM &\nConnection Pool"]
    end

    subgraph Storage["Vector Storage (Port 5433)"]
        PG["PostgreSQL 17 + pgvector\nTable: documents\nColumn: embedding vector(768)"]
    end

    subgraph AI["Local AI (Port 11434)"]
        Ollama["Ollama Instance"]
        EmbedModel["embeddinggemma-2:270m\n(768-dim embeddings)"]
        LLMModel["qwen3.5:4b\n(Context-grounded answering)"]
    end

    UI --> Rewrites
    Rewrites --> API
    API --> Extract --> Chunk --> OllamaClient
    API --> RAG
    RAG --> OllamaClient
    OllamaClient --> Ollama
    Ollama --> EmbedModel
    Ollama --> LLMModel
    RAG --> DBEngine
    Chunk --> DBEngine
    DBEngine --> PG
```

---

## 📁 Project Directory Structure

```text
.
├── backend/                                # Python FastAPI Backend Service
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                         # FastAPI app factory, CORS, OpenAPI metadata & lifespan
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py                   # Pydantic Settings, environment variables & fallbacks
│   │   │   ├── database.py                 # SQLAlchemy engine, session maker & pgvector extension initializer
│   │   │   └── exceptions.py               # Custom exceptions (AppException, OllamaModelError, etc.)
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   └── document.py                 # SQLAlchemy Document model with pgvector Vector(768)
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   ├── document.py                 # Pydantic models: DocumentUploadResponse, DocumentSummary, etc.
│   │   │   └── rag.py                      # Pydantic models: AskRequest, AskResponse, RetrievedChunk, Health
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── text_extractor.py           # Extracts text from PDF documents using pypdf
│   │   │   ├── text_chunker.py             # Splits text into overlapping sliding-window chunks
│   │   │   ├── ollama_service.py           # Client for Ollama embeddings and chat completions
│   │   │   └── rag_service.py              # Semantic vector search & RAG answer synthesis pipeline
│   │   └── api/
│   │       ├── __init__.py
│   │       ├── router.py                   # Central API route aggregator with tag definitions
│   │       └── endpoints/
│   │           ├── __init__.py
│   │           ├── upload.py               # POST /api/upload (PDF ingestion & indexing)
│   │           ├── ask.py                  # GET & POST /api/ask (Semantic search + LLM response)
│   │           ├── documents.py            # GET & DELETE /api/documents (Document management)
│   │           └── health.py               # GET /api/health (Database, pgvector, Ollama status)
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_chunker.py                 # Unit tests for chunking algorithm & boundary conditions
│   │   ├── test_extractor.py               # Unit tests for file text extraction
│   │   └── test_rag_service.py             # Unit tests for RAG pipeline and agent instructions
│   ├── .env                                # Active backend environment configuration
│   ├── .env.example                        # Template for backend environment variables
│   ├── .gitignore                          # Python-specific gitignore
│   ├── Dockerfile                          # Production container image for FastAPI backend
│   ├── docker-compose.yml                  # Backend-specific multi-container orchestration
│   ├── requirements.txt                    # Pinned Python package dependencies
│   ├── run.py                              # Local development server launcher
│   └── README.md                           # Backend & Swagger UI specific documentation
│
├── frontend/                               # Next.js 16 (React 19) Frontend Application
│   ├── app/
│   │   ├── layout.tsx                      # Root layout with ThemeProvider, ambient gradients & metadata
│   │   ├── page.tsx                        # Main dashboard coordinating upload, list, chat & health
│   │   ├── globals.css                     # Tailwind directives, theme variables, glassmorphic styling
│   │   └── providers.tsx                   # Client-side next-themes provider wrapper
│   ├── components/
│   │   ├── Navbar.tsx                      # Top sticky navigation bar with status pill & Swagger link
│   │   ├── ThemeToggle.tsx                 # Smooth dark/light mode toggle with rotating icons
│   │   ├── DocumentUpload.tsx              # Drag-and-drop PDF upload card with loading animations
│   │   ├── DocumentList.tsx                # Card listing indexed documents, chunk counts & delete actions
│   │   ├── ChatSection.tsx                 # Interactive Q&A chat interface with prompt suggestions
│   │   ├── CitationCard.tsx                # Accordion displaying retrieved text passages & match %
│   │   ├── SystemHealth.tsx                # Real-time health status card for DB, pgvector, Ollama
│   │   └── icons.tsx                       # Standalone SVG icon components (no external icon font dependencies)
│   ├── lib/
│   │   ├── api.ts                          # Strongly-typed fetch client for all backend endpoints
│   │   └── utils.ts                        # Tailwind CSS class merger utility (clsx + twMerge)
│   ├── types/
│   │   └── index.ts                        # TypeScript interfaces matching backend schemas
│   ├── .env.example                        # Frontend environment variable template
│   ├── .env.local                          # Local frontend environment variables (proxy URL)
│   ├── .gitignore                          # Node/Next.js-specific gitignore
│   ├── Dockerfile                          # Production container image for Next.js frontend
│   ├── next.config.mjs                     # Next.js configuration with backend proxy rewrites
│   ├── package.json                        # Next.js 16, React 19, Tailwind CSS, next-themes dependencies
│   ├── postcss.config.mjs                  # PostCSS configuration with Tailwind & Autoprefixer
│   ├── tailwind.config.ts                  # Tailwind configuration with dark mode & custom color gradients
│   ├── tsconfig.json                       # TypeScript compiler options & path aliases (@/*)
│   └── README.md                           # Frontend-specific documentation
│
├── docker-compose.yml                      # Unified root Docker Compose (pgvector + FastAPI + Next.js)
├── .gitignore                              # Clean root gitignore (Python + Node/Next.js)
└── README.md                               # Project documentation
```

---

## 🔄 End-to-End Application Workflows

### 1. Document Ingestion & Vector Indexing Workflow

The ingestion pipeline handles file uploads, text extraction, sliding-window chunking, vector embedding generation, and database indexing:

```mermaid
sequenceDiagram
    autonumber
    actor User as User Browser
    participant FE as Next.js 16 Frontend
    participant API as FastAPI /api/upload
    participant Ext as FileTextExtractor
    participant Chunk as TextChunker
    participant Ollama as Ollama embeddinggemma-2:270m
    participant DB as PostgreSQL pgvector

    User->>FE: Select / Drag & Drop PDF (<= 10MB)
    User->>FE: Click "Index Document to Vector Store"
    FE->>API: POST /api/upload (multipart/form-data)
    API->>API: Validate file extension (.pdf) and size limit
    API->>Ext: extract(content, filename)
    Ext-->>API: Extracted raw text string
    alt Text is empty
        API-->>FE: 422 Unprocessable Entity ("No extractable text found.")
    end
    API->>Chunk: chunk(text, size=1000, overlap=200)
    Chunk-->>API: Array of string chunks
    API->>Ollama: POST /api/embed (model: embeddinggemma-2:270m, input: [chunks])
    Ollama-->>API: Array of 768-dimensional float vectors
    API->>DB: INSERT into documents (source_file, chunk_index, content, embedding)
    DB-->>API: Commit successful
    API-->>FE: 200 OK {"message": "Indexed file.pdf into N chunks", "chunks_count": N}
    FE-->>User: Display success banner & auto-refresh document list
```

#### Ingestion Pipeline Breakdown:
1. **Validation:** The uploaded file is verified for `.pdf` extension and checked against the maximum allowed limit (`10 MB`).
2. **Text Extraction (`FileTextExtractor`):** The PDF stream is parsed page-by-page using `pypdf`, concatenating non-empty text pages with paragraph delimiters.
3. **Sliding-Window Chunking (`TextChunker`):**
   - **Chunk Size:** `1000` characters.
   - **Chunk Overlap:** `200` characters.
   - **Step:** `800` characters (`chunk_size - overlap`).
   - Overlap guarantees that sentences spanning boundary edges remain contextually intact.
4. **Batch Embedding Generation (`OllamaService`):**
   - Chunks are dispatched in batch to Ollama's `POST /api/embed` endpoint using `embeddinggemma-2:270m`.
   - Each chunk produces a 768-dimensional vector.
5. **Database Persistence:**
   - Chunks and their embeddings are committed in batch into the PostgreSQL `documents` table via SQLAlchemy.

---

### 2. Semantic Retrieval & Question Answering (RAG) Workflow

When a question is submitted, the system performs vector similarity search in `pgvector` and supplies the retrieved passages to the LLM:

```mermaid
sequenceDiagram
    autonumber
    actor User as User Browser
    participant FE as Next.js 16 Frontend
    participant API as FastAPI /api/ask
    participant RAG as RAGService
    participant Ollama as Ollama Service
    participant DB as PostgreSQL pgvector

    User->>FE: Types question (e.g., "What are the main findings?")
    FE->>API: POST /api/ask {"question": "..."}
    API->>RAG: answer_question(question, db)
    RAG->>Ollama: generate_embedding(question) [embeddinggemma-2:270m]
    Ollama-->>RAG: 768-dim query vector
    RAG->>DB: Query top 5 chunks where cosine_distance <= 0.6 (similarity >= 0.4)
    DB-->>RAG: Matched chunks (content, similarity, metadata)
    alt No chunks meet similarity threshold (>= 0.4)
        RAG-->>API: "I don't know based on the uploaded documents.", []
    else Chunks retrieved
        RAG->>RAG: Construct prompt with retrieved passages & system instructions
        RAG->>Ollama: POST /api/chat [qwen3.5:4b] (system instructions + context prompt)
        Ollama-->>RAG: Synthesized answer
        RAG-->>API: answer text, retrieved_chunks metadata
    end
    API-->>FE: 200 OK {"answer": "...", "retrieved_chunks": [...]}
    FE-->>User: Render assistant message with expandable Citation Cards
```

#### RAG Retrieval Details:
- **Cosine Distance Metric:** pgvector's `<=>` operator computes cosine distance (`0` = identical, `2` = diametrically opposed).
- **Cosine Similarity:** Calculated as `1.0 - cosine_distance`.
- **Filtering Threshold:** Chunks with cosine similarity `< 0.4` (`distance > 0.6`) are excluded to avoid hallucinations.
- **System Instructions:**
  > *"Answer questions using only information found via the document search tool. If the search doesn't return anything relevant, say you don't know."*
- **Context Injection:** Formatted as labeled passages (`--- Passage 1 (Source: doc.pdf, Chunk: 0) ---`) before being passed to `qwen3.5:4b`.

---

### 3. Frontend Architecture & State Management Workflow

The **Next.js 16** frontend is built on the React 19 App Router with client-side reactive components:

```mermaid
flowchart LR
    subgraph UI_State["Next.js 16 Dashboard State (page.tsx)"]
        DocsState["documents[] State"]
        HealthState["health State"]
        ChatState["messages[] State"]
    end

    subgraph Actions["Component Interactions"]
        UpComp["DocumentUpload"] -->|onUploadSuccess| ReloadDocs["loadDocuments()"]
        ListComp["DocumentList"] -->|onDelete / onRefresh| ReloadDocs
        HealthComp["SystemHealth"] -->|Poll (30s) / onRefresh| ReloadHealth["loadHealth()"]
        ChatComp["ChatSection"] -->|askQuestion()| AppendMsg["Append User & AI Messages"]
    end

    ReloadDocs --> DocsState
    ReloadHealth --> HealthState
    AppendMsg --> ChatState
```

#### Frontend Architecture Highlights:
- **Zero-CORS Rewrites:** `next.config.mjs` proxies `/api/:path*` to the backend, enabling the browser to call relative paths (`/api/upload`, `/api/ask`) without CORS preflight failures.
- **Dark/Light Mode:** Powered by `next-themes` and Tailwind CSS `class` strategy. An ambient background mesh adapts dynamically between cosmic dark surfaces and frosted light surfaces.
- **Interactive Citations:** The `CitationCard` component provides an accordion view displaying the exact source filename, chunk number, and a gradient percentage badge (e.g. `92.4% match`).

---

### 4. Document Management & Health Monitoring Workflow

- **Document Listing (`GET /api/documents`):** Aggregates chunks by `source_file` in PostgreSQL, returning total chunks and initial indexing timestamp.
- **Document Deletion (`DELETE /api/documents/{source_file}`):** Deletes all chunks and vector embeddings associated with a given filename.
- **Health Verification (`GET /api/health`):**
  - Executes `SELECT 1;` on PostgreSQL to test connection liveliness.
  - Checks `pg_extension` for the `vector` extension version.
  - Queries Ollama's `/api/tags` to ensure both `embeddinggemma-2:270m` and `qwen3.5:4b` are available.

---

## 📖 Interactive Swagger & OpenAPI Documentation

FastAPI automatically generates interactive API documentation with live "Try it out" execution:

| Documentation Tool | URL | Description |
| :--- | :--- | :--- |
| **Swagger UI** | [http://localhost:8000/docs](http://localhost:8000/docs) | Interactive testing for all endpoints with file picker & JSON payloads |
| **ReDoc** | [http://localhost:8000/redoc](http://localhost:8000/redoc) | Clean, responsive technical documentation specification |
| **OpenAPI Schema** | [http://localhost:8000/openapi.json](http://localhost:8000/openapi.json) | Raw OpenAPI 3.1.0 JSON schema |

---

## ⚙️ Configuration Reference

### Backend Configuration (`backend/.env`)

| Variable | Default Value | Description |
| :--- | :--- | :--- |
| `APP_NAME` | `"FastAPI RAG App"` | Application display name |
| `APP_ENV` | `local` | Environment mode (`local`, `production`) |
| `DEBUG` | `true` | Enable debug logs and auto-reload |
| `HOST` | `0.0.0.0` | Server binding address |
| `PORT` | `8000` | Server port |
| `DB_HOST` | `127.0.0.1` | PostgreSQL database host |
| `DB_PORT` | `5433` | PostgreSQL port (matches Docker Compose port) |
| `DB_DATABASE`| `rag_app` | Database name |
| `DB_USERNAME`| `root` | Database user |
| `DB_PASSWORD`| `secret` | Database password |
| `OLLAMA_URL` | `http://localhost:11434` | Ollama service base URL |
| `OLLAMA_EMBED_MODEL` | `embeddinggemma-2:270m` | 768-dimensional embedding model |
| `OLLAMA_TEXT_MODEL` | `qwen3.5:4b` | Text generation LLM |
| `CHUNK_SIZE` | `1000` | Text chunk character length |
| `CHUNK_OVERLAP` | `200` | Character overlap between consecutive chunks |
| `SIMILARITY_THRESHOLD` | `0.4` | Minimum cosine similarity score for retrieval |
| `MAX_RETRIEVED_CHUNKS` | `5` | Maximum number of chunks supplied to the LLM |
| `MAX_UPLOAD_SIZE_MB` | `10` | Maximum uploaded PDF file size (MB) |

### Frontend Configuration (`frontend/.env.local`)

| Variable | Default Value | Description |
| :--- | :--- | :--- |
| `BACKEND_API_URL` | `http://127.0.0.1:8000` | Destination for Next.js server-side API proxy rewrites |
| `NEXT_PUBLIC_API_URL`| `/api` | Client-facing base API path |

---

## 🚀 Quick Start Guide

### Option A: One-Command Docker Compose (Recommended)

Start the entire stack (PostgreSQL + pgvector, FastAPI backend, and Next.js frontend) with one command:

```bash
docker compose up --build -d
```

- **Next.js Frontend:** [http://localhost:3000](http://localhost:3000)
- **FastAPI Swagger Docs:** [http://localhost:8000/docs](http://localhost:8000/docs)
- **PostgreSQL pgvector:** `localhost:5433`

---

### Option B: Manual Local Setup

#### Step 1: Start PostgreSQL with pgvector

```bash
docker compose up -d db
```

#### Step 2: Start Ollama and Download Models

Ensure Ollama is running (`http://localhost:11434`), then pull the required models:

```bash
ollama pull embeddinggemma-2:270m
ollama pull qwen3.5:4b
```

#### Step 3: Run the FastAPI Backend

```bash
cd backend

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start backend server
python run.py
```

*The backend starts at [http://localhost:8000](http://localhost:8000). Root `/` redirects to Swagger UI at `/docs`.*

#### Step 4: Run the Next.js 16 Frontend

Open a new terminal window:

```bash
cd frontend

# Install dependencies
npm install

# Start Next.js development server
npm run dev
```

*The frontend starts at [http://localhost:3000](http://localhost:3000).*

---

## 📡 API Endpoints Reference

### 1. Upload & Index Document
- **Method:** `POST`
- **Path:** `/api/upload` (also available at `/upload`)
- **Content-Type:** `multipart/form-data`
- **Form Field:** `file` (PDF file, max 10MB)
- **Response (200 OK):**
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
- **Response (200 OK):**
  ```json
  {
    "answer": "The document describes vector embeddings and semantic search.",
    "retrieved_chunks": [
      {
        "id": 1,
        "source_file": "sample.pdf",
        "chunk_index": 0,
        "content": "Vector embeddings represent text as numerical vectors in high-dimensional space...",
        "similarity": 0.8624
      }
    ]
  }
  ```

### 3. Ask Question (POST)
- **Method:** `POST`
- **Path:** `/api/ask`
- **Content-Type:** `application/json`
- **Body:**
  ```json
  {
    "question": "What are the main conclusions?"
  }
  ```

### 4. List Indexed Documents
- **Method:** `GET`
- **Path:** `/api/documents`
- **Response (200 OK):**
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
- **Response (200 OK):**
  ```json
  {
    "message": "Successfully deleted all chunks for 'sample.pdf'.",
    "deleted_chunks": 12
  }
  ```

### 6. System Health Check
- **Method:** `GET`
- **Path:** `/api/health`
- **Response (200 OK):**
  ```json
  {
    "status": "healthy",
    "database": "connected",
    "pgvector": "enabled (v0.8.0)",
    "ollama": "connected",
    "embedding_model": "embeddinggemma-2:270m",
    "text_model": "qwen3.5:4b"
  }
  ```

---

## 🧪 Running Backend Tests

The backend includes a comprehensive test suite covering the sliding-window text chunker, PDF and text extraction, and the RAG semantic retrieval pipeline:

```bash
cd backend
python3 -m unittest discover -s tests -v
```

All tests execute with 100% pass rate:
```text
test_chunker_alias_compatibility ... ok
test_chunker_empty_string ... ok
test_chunker_multibyte_unicode ... ok
test_chunker_short_text ... ok
test_chunker_sliding_window_overlap ... ok
test_extract_markdown ... ok
test_extract_no_extension ... ok
test_extract_plain_text ... ok
test_extract_unsupported_extension ... ok
test_agent_instructions ... ok
test_answer_question_no_chunks ... ok
test_answer_question_with_retrieved_chunks ... ok
```
