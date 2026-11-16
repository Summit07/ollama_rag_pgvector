# Full-Stack Local RAG Application

An AI-powered **Retrieval-Augmented Generation (RAG)** platform featuring a **Python FastAPI** backend, a modern **Next.js 16** frontend (with Tailwind CSS and Dark/Light mode), **PostgreSQL with pgvector**, and local **Ollama** models.

---

## 🏗️ Architecture

```text
├── backend/                       # Python FastAPI Backend
│   ├── app/
│   │   ├── main.py                # FastAPI factory, CORS, OpenAPI setup & lifespan
│   │   ├── core/                  # Settings, database connection, pgvector init, exceptions
│   │   ├── models/                # SQLAlchemy Document model (Vector 768 dims)
│   │   ├── schemas/               # Pydantic request/response schemas
│   │   ├── services/              # PDF text extractor, text chunker, Ollama API, RAG service
│   │   └── api/                   # REST endpoints (/upload, /ask, /documents, /health)
│   ├── tests/                     # Unit and integration tests
│   ├── requirements.txt           # Python dependencies
│   ├── Dockerfile                 # Backend container image
│   ├── run.py                     # Development server entry point
│   └── README.md                  # Backend & Swagger UI guide
│
├── frontend/                      # Next.js 16 (React 19) Frontend
│   ├── app/                       # App Router: layout, providers, globals.css, dashboard page
│   ├── components/                # Navbar, ThemeToggle, DocumentUpload, DocumentList, ChatSection, CitationCard, SystemHealth
│   ├── lib/                       # Typed API client & utilities
│   ├── types/                     # TypeScript API response definitions
│   ├── tailwind.config.ts         # Tailwind CSS with dark mode and color gradients
│   ├── next.config.mjs            # Next.js config with backend API proxy rewrites
│   ├── package.json               # Next.js 16, React 19, Tailwind CSS, next-themes
│   ├── Dockerfile                 # Frontend container image
│   └── README.md                  # Frontend guide
│
└── docker-compose.yml             # Unified Docker Compose (pgvector + FastAPI + Next.js)
```

---

## ⚡ Key Features

- **Local AI:** Powered entirely by locally running models via Ollama (`nomic-embed-text` for embeddings and `qwen3.5:9b` for generation).
- **FastAPI Backend:** High-performance REST APIs with interactive **Swagger UI** (`/docs`) and **ReDoc** (`/redoc`).
- **Next.js 16 Frontend:** App Router architecture with Tailwind CSS, vibrant gradients, and **next-themes** for seamless Dark & Light mode.
- **PostgreSQL pgvector:** 768-dimensional vector embeddings stored and queried with cosine similarity (`<=>`).
- **Sliding Window Chunking:** Documents are split into 1,000-character chunks with 200-character overlap for optimal context retention.
- **Explainable Citations:** Every AI answer includes exact source file passages, chunk indexes, and similarity match percentages.
- **System Health Monitor:** Real-time connectivity checks for PostgreSQL, pgvector extension, and Ollama models.

---

## 🚀 Quick Start Guide

### 1. Prerequisites

- **Python 3.10+** (Python 3.12 recommended)
- **Node.js 18+** (Node.js 22 recommended) & **npm**
- **Docker** (for PostgreSQL with pgvector)
- **Ollama** installed and running locally

Pull the required Ollama models:

```bash
ollama pull nomic-embed-text
ollama pull qwen3.5:9b
```

---

### 2. Start PostgreSQL with pgvector

From the project root directory:

```bash
docker compose up -d db
```

*PostgreSQL with pgvector will be available on `localhost:5433` (database: `rag_app`, user: `root`, password: `secret`).*

---

### 3. Run the FastAPI Backend

```bash
cd backend

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start FastAPI server
python run.py
```

- **Backend API:** [http://localhost:8000](http://localhost:8000)
- **Interactive Swagger Docs:** [http://localhost:8000/docs](http://localhost:8000/docs)
- **ReDoc Documentation:** [http://localhost:8000/redoc](http://localhost:8000/redoc)

---

### 4. Run the Next.js 16 Frontend

In a new terminal window:

```bash
cd frontend

# Install dependencies
npm install

# Start Next.js development server
npm run dev
```

- **Frontend Interface:** [http://localhost:3000](http://localhost:3000)

---

## 🐳 Running Everything with Docker Compose

You can launch the entire stack (PostgreSQL + pgvector, FastAPI backend, and Next.js frontend) with a single command:

```bash
docker compose up --build -d
```

- **Next.js Frontend:** [http://localhost:3000](http://localhost:3000)
- **FastAPI Swagger UI:** [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 📡 API Endpoints Reference

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/upload` | Upload a PDF document, chunk text, generate embeddings & index into pgvector |
| `GET` | `/api/ask?question=...` | Submit a question and receive an AI answer grounded in retrieved chunks |
| `POST` | `/api/ask` | Submit a question via JSON payload (`{"question": "..."}`) |
| `GET` | `/api/documents` | List all indexed documents with their total chunk counts |
| `DELETE` | `/api/documents/{file}` | Delete all indexed chunks and embeddings for a document |
| `GET` | `/api/health` | Check connectivity of PostgreSQL, pgvector extension, and Ollama |

---

## 🧪 Running Backend Tests

```bash
cd backend
python3 -m unittest discover -s tests -v
```
