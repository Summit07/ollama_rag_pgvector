export interface DocumentUploadResponse {
  message: string;
  filename?: string;
  chunks_count?: number;
}

export interface RetrievedChunk {
  id: number;
  source_file: string;
  chunk_index: number;
  content: string;
  similarity: number;
}

export interface AskResponse {
  answer: string;
  retrieved_chunks?: RetrievedChunk[];
}

export interface DocumentSummary {
  source_file: string;
  total_chunks: number;
  first_indexed_at?: string;
}

export interface DocumentDeleteResponse {
  message: string;
  deleted_chunks: number;
}

export interface HealthResponse {
  status: "healthy" | "degraded" | "unhealthy" | string;
  database: string;
  pgvector: string;
  ollama: string;
  embedding_model: string;
  text_model: string;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  retrieved_chunks?: RetrievedChunk[];
  timestamp: string;
  isError?: boolean;
}
