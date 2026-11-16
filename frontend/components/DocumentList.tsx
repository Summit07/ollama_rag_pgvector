"use client";

import React, { useState } from "react";
import { deleteDocument } from "@/lib/api";
import { DocumentSummary } from "@/types";
import {
  FileTextIcon,
  LayersIcon,
  RefreshIcon,
  Trash2Icon,
} from "./icons";

interface DocumentListProps {
  documents: DocumentSummary[];
  loading: boolean;
  onRefresh: () => void;
}

export function DocumentList({
  documents,
  loading,
  onRefresh,
}: DocumentListProps) {
  const [deletingFile, setDeletingFile] = useState<string | null>(null);

  const handleDelete = async (sourceFile: string) => {
    if (!confirm(`Are you sure you want to delete all chunks for "${sourceFile}"?`)) {
      return;
    }

    setDeletingFile(sourceFile);
    try {
      await deleteDocument(sourceFile);
      onRefresh();
    } catch (err: any) {
      alert(err.message || "Failed to delete document.");
    } finally {
      setDeletingFile(null);
    }
  };

  return (
    <div className="rounded-2xl glass-panel p-6 shadow-xl relative overflow-hidden transition-all">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2.5">
          <div className="p-2 rounded-xl bg-indigo-100 dark:bg-indigo-950/60 text-indigo-600 dark:text-indigo-300">
            <LayersIcon className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-base font-bold text-slate-800 dark:text-slate-100">
              Indexed Documents
            </h2>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              {documents.length} document{documents.length === 1 ? "" : "s"} in vector store
            </p>
          </div>
        </div>

        <button
          onClick={onRefresh}
          disabled={loading}
          className="p-2 rounded-xl hover:bg-slate-100 dark:hover:bg-slate-800 text-slate-500 dark:text-slate-400 transition-colors"
          title="Refresh documents list"
        >
          <RefreshIcon className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
        </button>
      </div>

      {loading && documents.length === 0 ? (
        <div className="py-8 text-center text-xs text-slate-400 animate-pulse">
          Loading indexed documents...
        </div>
      ) : documents.length === 0 ? (
        <div className="py-8 text-center border border-dashed border-slate-200 dark:border-slate-800 rounded-xl">
          <FileTextIcon className="w-8 h-8 text-slate-300 dark:text-slate-600 mx-auto mb-2" />
          <p className="text-xs font-medium text-slate-600 dark:text-slate-400">
            No documents indexed yet
          </p>
          <p className="text-[11px] text-slate-400 dark:text-slate-500 mt-0.5">
            Upload a PDF above to begin semantic RAG search
          </p>
        </div>
      ) : (
        <div className="space-y-2.5 max-h-[280px] overflow-y-auto pr-1">
          {documents.map((doc) => (
            <div
              key={doc.source_file}
              className="p-3 rounded-xl bg-slate-50/70 dark:bg-slate-900/60 border border-slate-200/70 dark:border-slate-800/70 flex items-center justify-between group hover:border-purple-300 dark:hover:border-purple-900/60 transition-all"
            >
              <div className="flex items-center gap-3 min-w-0">
                <div className="p-2 rounded-lg bg-purple-50 dark:bg-purple-950/40 text-purple-600 dark:text-purple-400 shrink-0">
                  <FileTextIcon className="w-4 h-4" />
                </div>
                <div className="min-w-0">
                  <p
                    className="text-xs font-semibold text-slate-800 dark:text-slate-200 truncate"
                    title={doc.source_file}
                  >
                    {doc.source_file}
                  </p>
                  <p className="text-[11px] text-slate-400">
                    <span className="font-medium text-purple-600 dark:text-purple-400">
                      {doc.total_chunks}
                    </span>{" "}
                    vector chunks
                  </p>
                </div>
              </div>

              <button
                onClick={() => handleDelete(doc.source_file)}
                disabled={deletingFile === doc.source_file}
                className="opacity-60 group-hover:opacity-100 p-1.5 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50 dark:hover:bg-rose-950/50 transition-all"
                title={`Delete ${doc.source_file}`}
              >
                {deletingFile === doc.source_file ? (
                  <div className="w-3.5 h-3.5 border-2 border-rose-500/30 border-t-rose-500 rounded-full animate-spin" />
                ) : (
                  <Trash2Icon className="w-4 h-4" />
                )}
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
