# Next.js 16 RAG Application Frontend

An attractive, modern **Next.js 16** frontend interface built with **Tailwind CSS** and **next-themes** (Dark & Light mode) to interact with the Python **FastAPI** RAG backend powered by **PostgreSQL (pgvector)** and **Ollama**.

---

## ✨ Features

- **⚡ Next.js 16 (App Router):** Fast, modern React 19 architecture with server/client component optimization.
- **🎨 Tailwind CSS & Vibrant Gradients:** Polished UI with glassmorphic cards, gradient accents, glowing borders, and responsive layouts.
- **🌓 Dark & Light Mode (`next-themes`):** Smooth, persistent theme switching between dark, light, and system preferences.
- **📄 PDF Document Upload:** Drag-and-drop or file picker with 10MB validation, instant feedback, and indexed chunk count display.
- **💬 Semantic Q&A Chat:** Ask questions in natural language and receive answers from Ollama (`qwen3.5:4b`).
- **🔍 Context Citations & Similarity Scores:** Expandable retrieved passages showing pgvector cosine similarity percentages (e.g. `92.4% match`).
- **📚 Document Management:** View all indexed documents, total chunk counts, and delete documents with one click.
- **🩺 Live System Health:** Real-time connectivity monitor for PostgreSQL, pgvector extension, and Ollama models.
- **🔄 Zero-CORS Next.js Rewrites:** Automatically proxies `/api/*` to the FastAPI backend at `http://127.0.0.1:8000/api/*`.

---

## 📁 Folder Structure

```text
frontend/
├── app/
│   ├── layout.tsx              # Root layout with ThemeProvider, gradient orbs, and metadata
│   ├── page.tsx                # Main dashboard page integrating all components
│   ├── globals.css             # Tailwind directives, theme variables, glassmorphism styles
│   └── providers.tsx           # Client-side next-themes provider wrapper
├── components/
│   ├── Navbar.tsx              # Top sticky navigation with logo, health pill & Swagger link
│   ├── ThemeToggle.tsx         # Dark/Light mode toggle button with smooth icon rotation
│   ├── DocumentUpload.tsx      # Drag-and-drop PDF upload card with progress indicator
│   ├── DocumentList.tsx        # Card showing indexed files, chunks, and deletion
│   ├── ChatSection.tsx         # Interactive Q&A chat with prompt suggestions and answer streaming
│   ├── CitationCard.tsx        # Accordion showing retrieved passages & similarity percentages
│   ├── SystemHealth.tsx        # Status card for PostgreSQL, pgvector, and Ollama
│   └── icons.tsx               # Self-contained SVG icon components
├── lib/
│   ├── api.ts                  # Typed client functions for FastAPI endpoints
│   └── utils.ts                # cn utility function (clsx + twMerge)
├── types/
│   └── index.ts                # TypeScript interfaces matching FastAPI backend schemas
├── .env.example                # Environment variable template
├── .env.local                  # Local development environment configuration
├── next.config.mjs             # Next.js configuration with backend API rewrites
├── tailwind.config.ts          # Tailwind configuration with dark mode and custom gradients
├── tsconfig.json               # TypeScript compiler configuration
├── package.json                # Next.js 16, React 19, Tailwind CSS, next-themes dependencies
└── README.md                   # Documentation
```

---

## 🚀 Getting Started

### 1. Prerequisites

Make sure the FastAPI backend and its dependencies are running:
- **FastAPI Backend:** `http://localhost:8000` (from `backend/` folder)
- **PostgreSQL (pgvector):** Port `5433` (via Docker Compose)
- **Ollama:** `http://localhost:11434` with `embeddinggemma-2:270m` and `qwen3.5:4b`

### 2. Install Dependencies

From the `frontend` directory:

```bash
cd frontend
npm install
```

### 3. Configure Environment Variables

The `.env.local` file is pre-configured with default settings:

```env
BACKEND_API_URL=http://127.0.0.1:8000
NEXT_PUBLIC_API_URL=/api
```

### 4. Run the Development Server

```bash
npm run dev
```

Open **[http://localhost:3000](http://localhost:3000)** in your browser.

---

## 🖥️ User Interface Overview

### 1. Uploading Documents
1. Drag and drop any PDF file (up to 10MB) into the **Upload Document** zone, or click to browse.
2. Click **Index Document to Vector Store**.
3. The file will be extracted, chunked (1,000 chars with 200 overlap), embedded via `embeddinggemma-2:270m`, and stored into pgvector.
4. The **Indexed Documents** list updates automatically with the new chunk count.

### 2. Asking Questions (RAG)
1. In the **Ask Your Documents** section on the right, type your question or click one of the suggested prompts (e.g. *"What is this document about?"*).
2. The question is embedded, matched against top vector chunks in PostgreSQL (similarity threshold `>= 0.4`), and answered by `qwen3.5:4b`.
3. Click on the **Retrieved Context** citations to inspect the exact passages and match percentages used to answer the question.

### 3. Theme Switching (Dark & Light Mode)
- Click the sun/moon icon in the top navigation bar to toggle between Dark mode and Light mode.
- The UI applies adaptive gradients and ambient orbs optimized for both themes.

### 4. Swagger API Link
- Click the **Swagger API** button in the navbar to open the interactive FastAPI documentation at `http://localhost:8000/docs`.

---

## 🛠️ Production Build

To build the application for production:

```bash
npm run build
npm start
```
