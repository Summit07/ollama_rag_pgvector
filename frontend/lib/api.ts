import {
  AskResponse,
  DocumentDeleteResponse,
  DocumentSummary,
  DocumentUploadResponse,
  HealthResponse,
} from "@/types";

// Base API URL: uses relative /api for client-side rewrites or explicit env URL
const API_BASE = process.env.NEXT_PUBLIC_API_URL || "/api";

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
    this.name = "ApiError";
  }
}

/**
 * Upload a PDF file to the FastAPI backend for text extraction, chunking, and embedding.
 */
export async function uploadDocument(file: File): Promise<DocumentUploadResponse> {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_BASE}/upload`, {
    method: "POST",
    body: formData,
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    const errorMsg = data.detail || data.message || `Upload failed with status ${response.status}`;
    throw new ApiError(errorMsg, response.status);
  }

  return data as DocumentUploadResponse;
}

/**
 * Submit a question about indexed documents to the FastAPI RAG agent.
 */
export async function askQuestion(question: string): Promise<AskResponse> {
  const response = await fetch(`${API_BASE}/ask`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ question }),
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    const errorMsg = data.detail || data.message || `Question request failed (${response.status})`;
    throw new ApiError(errorMsg, response.status);
  }

  return data as AskResponse;
}

/**
 * Fetch the list of all indexed documents and their chunk counts.
 */
export async function fetchDocuments(): Promise<DocumentSummary[]> {
  const response = await fetch(`${API_BASE}/documents`, {
    cache: "no-store",
  });

  if (!response.ok) {
    throw new ApiError(`Failed to fetch documents (${response.status})`, response.status);
  }

  return response.json();
}

/**
 * Delete all chunks for a specific source document.
 */
export async function deleteDocument(sourceFile: string): Promise<DocumentDeleteResponse> {
  const response = await fetch(`${API_BASE}/documents/${encodeURIComponent(sourceFile)}`, {
    method: "DELETE",
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    const errorMsg = data.detail || data.message || `Failed to delete document (${response.status})`;
    throw new ApiError(errorMsg, response.status);
  }

  return data as DocumentDeleteResponse;
}

/**
 * Check connectivity of PostgreSQL, pgvector extension, and Ollama AI.
 */
export async function fetchHealth(): Promise<HealthResponse> {
  const response = await fetch(`${API_BASE}/health`, {
    cache: "no-store",
  });

  if (!response.ok) {
    throw new ApiError(`Health check failed (${response.status})`, response.status);
  }

  return response.json();
}
