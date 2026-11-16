"use client";

import React, { useEffect, useState } from "react";
import { Navbar } from "@/components/Navbar";
import { DocumentUpload } from "@/components/DocumentUpload";
import { DocumentList } from "@/components/DocumentList";
import { SystemHealth } from "@/components/SystemHealth";
import { ChatSection } from "@/components/ChatSection";
import { fetchDocuments, fetchHealth } from "@/lib/api";
import { DocumentSummary, HealthResponse } from "@/types";
import { SparklesIcon } from "@/components/icons";

export default function Home() {
  const [documents, setDocuments] = useState<DocumentSummary[]>([]);
  const [loadingDocs, setLoadingDocs] = useState(true);
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [loadingHealth, setLoadingHealth] = useState(true);

  const loadDocuments = async () => {
    setLoadingDocs(true);
    try {
      const docs = await fetchDocuments();
      setDocuments(docs);
    } catch (err) {
      console.warn("Could not fetch documents:", err);
    } finally {
      setLoadingDocs(false);
    }
  };

  const loadHealth = async () => {
    setLoadingHealth(true);
    try {
      const data = await fetchHealth();
      setHealth(data);
    } catch (err) {
      console.warn("Could not fetch health:", err);
    } finally {
      setLoadingHealth(false);
    }
  };

  useEffect(() => {
    loadDocuments();
    loadHealth();
    const interval = setInterval(loadHealth, 30000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="flex flex-col min-h-screen">
      {/* Top Navigation */}
      <Navbar health={health} loadingHealth={loadingHealth} />

      {/* Main Content Area */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-8">
        {/* Hero Section */}
        <div className="text-center max-w-3xl mx-auto space-y-3">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-semibold bg-gradient-to-r from-indigo-500/10 via-purple-500/10 to-pink-500/10 border border-purple-300/40 dark:border-purple-800/40 text-purple-700 dark:text-purple-300">
            <SparklesIcon className="w-3.5 h-3.5" />
            <span>Next.js 16 + FastAPI + PostgreSQL pgvector</span>
          </div>

          <h1 className="text-3xl sm:text-5xl font-extrabold tracking-tight">
            AI-Powered Document{" "}
            <span className="gradient-text">RAG Intelligence</span>
          </h1>

          <p className="text-sm sm:text-base text-slate-600 dark:text-slate-400">
            Upload your PDF documents, generate vector embeddings with{" "}
            <code className="text-xs px-1.5 py-0.5 rounded bg-slate-200 dark:bg-slate-800 font-mono text-purple-600 dark:text-purple-400">
              embeddinggemma-2:270m
            </code>
            , and query with{" "}
            <code className="text-xs px-1.5 py-0.5 rounded bg-slate-200 dark:bg-slate-800 font-mono text-purple-600 dark:text-purple-400">
              qwen3.5:4b
            </code>{" "}
            all running locally.
          </p>
        </div>

        {/* Dashboard Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          {/* Left Column: Documents & Health Controls (5 cols) */}
          <div className="lg:col-span-5 space-y-6">
            <DocumentUpload onUploadSuccess={loadDocuments} />
            <DocumentList
              documents={documents}
              loading={loadingDocs}
              onRefresh={loadDocuments}
            />
            <SystemHealth
              health={health}
              loading={loadingHealth}
              onRefresh={loadHealth}
            />
          </div>

          {/* Right Column: Interactive Chat & RAG Citations (7 cols) */}
          <div className="lg:col-span-7">
            <ChatSection />
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="mt-auto border-t border-slate-200/80 dark:border-slate-800/80 py-6 text-center text-xs text-slate-400">
        <div className="max-w-7xl mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-3">
          <span>
            RAG Studio · Next.js 16 Frontend for FastAPI Backend
          </span>
          <div className="flex items-center gap-4 text-[11px]">
            <a
              href="http://localhost:8000/docs"
              target="_blank"
              rel="noopener noreferrer"
              className="hover:text-purple-500 transition-colors"
            >
              Swagger Docs
            </a>
            <span>·</span>
            <a
              href="http://localhost:8000/redoc"
              target="_blank"
              rel="noopener noreferrer"
              className="hover:text-purple-500 transition-colors"
            >
              ReDoc
            </a>
            <span>·</span>
            <span>Local pgvector (768 dims)</span>
          </div>
        </div>
      </footer>
    </div>
  );
}
