# Laravel RAG App with PostgreSQL and Ollama

A locally running AI-powered **Retrieval-Augmented Generation (RAG)** application built with Laravel, PostgreSQL, pgvector, and Ollama. Upload PDF documents, generate embeddings, store document chunks as vectors, and ask questions based on the uploaded content.

## Features

- **PDF Upload:** Upload PDF documents through an API endpoint.
- **Text Extraction:** Extract text from PDF files.
- **Text Chunking:** Split documents into smaller, overlapping chunks.
- **Embedding Generation:** Generate vector embeddings using Ollama.
- **Vector Storage:** Store document chunks and embeddings in PostgreSQL with pgvector.
- **Semantic Search:** Retrieve relevant document chunks using similarity search.
- **AI-Powered Answers:** Generate answers based on retrieved document content.
- **Local AI:** Run language and embedding models locally using Ollama.
- **API Testing:** Test document uploads and questions using Postman.

## Tech Stack

- PHP
- Laravel
- PostgreSQL
- pgvector
- Laravel AI SDK
- Ollama
- Qwen 3.5 (`qwen3.5:9b`)
- Nomic Embed Text (`nomic-embed-text`)
- Postman

## How It Works

1. Upload a PDF document.
2. Extract the text from the PDF.
3. Split the extracted text into smaller chunks.
4. Generate embeddings for each chunk using Ollama.
5. Store the chunks and embeddings in PostgreSQL.
6. Submit a question through the API.
7. Search for relevant document chunks using vector similarity.
8. Send the retrieved information to the AI agent.
9. Return an answer based on the available document content.

## Requirements

Before running the project, make sure you have installed:

- PHP and Composer
- Laravel-compatible PHP extensions
- PostgreSQL with pgvector support
- Ollama
- The required AI models
- Postman or another API testing tool

## Installation

### 1. Clone the Repository

```bash
git clone https://gitlab.com/codesland/laravel-rag-app-with-postgresql-and-ollama.git
cd laravel-rag-app-with-postgresql-and-ollama
```

Replace the placeholders with your GitLab repository URL and project directory.

### 2. Install Dependencies

```bash
composer install
```

### 3. Configure Environment Variables

Copy the example environment file:

```bash
cp .env.example .env
```

On Windows Command Prompt, you can use:

```cmd
copy .env.example .env
```

Generate the application key:

```bash
php artisan key:generate
```

Configure your `.env` file with your PostgreSQL database credentials and application settings.

Example database configuration:

```env
DB_CONNECTION=pgsql
DB_HOST=127.0.0.1
DB_PORT=5433
DB_DATABASE=rag_app
DB_USERNAME=root
DB_PASSWORD=your_password
```

Update the values to match your local environment.

### 4. Start PostgreSQL with pgvector

If you use Docker Compose, configure the PostgreSQL service with a pgvector-compatible image, such as:

```yaml
services:
    postgres:
        image: pgvector/pgvector:pg17
        container_name: laravel_pgvector
        environment:
            POSTGRES_DB: rag_app
            POSTGRES_USER: root
            POSTGRES_PASSWORD: your_password
        ports:
            - "5433:5432"
        volumes:
            - pgvector_data:/var/lib/postgresql/data

volumes:
    pgvector_data:
```

Start the database:

```bash
docker compose up -d
```

Enable the vector extension in the `rag_app` database:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

### 5. Configure Ollama

Install and start Ollama, then download the required models:

```bash
ollama pull qwen3.5:9b
ollama pull nomic-embed-text
```

Make sure Ollama is running and accessible at:

```text
http://localhost:11434
```

Configure the Laravel AI SDK to use Ollama as the default provider, with `qwen3.5:9b` for text generation and `nomic-embed-text` for embeddings.

The embedding dimension must match the database vector column. This project uses **768 dimensions**.

### 6. Run Database Migrations

```bash
php artisan migrate
```

The database schema should include a `documents` table containing the source filename, chunk index, text content, vector embedding, and timestamps.

### 7. Start Laravel

```bash
php artisan serve
```

The application will typically be available at:

```text
http://127.0.0.1:8000
```

## API Endpoints

The examples below assume the routes are registered in Laravel's `routes/api.php` file. Adjust the URLs if your routes use a different prefix.

### Upload a PDF Document

**Endpoint:** `POST /api/upload`

Upload a PDF file and index its content for semantic search.

In Postman:

1. Select `POST`.
2. Enter `http://127.0.0.1:8000/api/upload`.
3. Open **Body → form-data**.
4. Add a field named `file`.
5. Change its type to **File** and select a PDF.
6. Send the request.

Example successful response:

```json
{
    "message": "Indexed example.pdf into 12 chunks"
}
```

The filename and chunk count depend on the uploaded document.

### Ask a Question

**Endpoint:** `GET /api/ask`

Submit a question about the indexed documents.

Example request:

```text
http://127.0.0.1:8000/api/ask?question=What%20is%20this%20document%20about?
```

Example response:

```json
{
    "answer": "The answer based on the relevant document content."
}
```

The actual answer depends on the uploaded documents and the question.

## Project Structure

The main application components include:

```text
app/
├── Ai/
│   └── Agents/
│       └── DocumentAskAgent.php
├── Http/
│   └── Controllers/
│       ├── DocumentUploadController.php
│       └── DocumentAskController.php
├── Models/
│   └── Document.php
└── Services/
    ├── TextChunker.php
    └── FileTextExtractor.php
```

The database migrations define the document storage structure and vector column.

## Configuration Notes

- **Text model:** `qwen3.5:9b`
- **Embedding model:** `nomic-embed-text`
- **Embedding dimensions:** `768`
- **Default Ollama URL:** `http://localhost:11434`
- **Chunk size:** `1000` characters
- **Chunk overlap:** `200` characters
- **Similarity threshold:** `0.4`
- **Maximum retrieved chunks:** `5`

These are the project's configured defaults and can be adjusted as needed.
