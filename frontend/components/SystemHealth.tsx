"use client";

import React from "react";
import { HealthResponse } from "@/types";
import { BotIcon, DatabaseIcon, RefreshIcon } from "./icons";

interface SystemHealthProps {
  health: HealthResponse | null;
  loading: boolean;
  onRefresh: () => void;
}

export function SystemHealth({ health, loading, onRefresh }: SystemHealthProps) {
  const isHealthy = health?.status === "healthy";

  return (
    <div className="rounded-2xl glass-panel p-6 shadow-xl relative overflow-hidden transition-all">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2.5">
          <div className="p-2 rounded-xl bg-teal-100 dark:bg-teal-950/60 text-teal-600 dark:text-teal-300">
            <DatabaseIcon className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-base font-bold text-slate-800 dark:text-slate-100">
              System & AI Health
            </h2>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Stack connectivity
            </p>
          </div>
        </div>

        <button
          onClick={onRefresh}
          disabled={loading}
          className="p-2 rounded-xl hover:bg-slate-100 dark:hover:bg-slate-800 text-slate-500 dark:text-slate-400 transition-colors"
          title="Refresh health status"
        >
          <RefreshIcon className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
        </button>
      </div>

      <div className="grid grid-cols-2 gap-3 text-xs">
        {/* Database */}
        <div className="p-3 rounded-xl bg-slate-50/70 dark:bg-slate-900/60 border border-slate-200/70 dark:border-slate-800/70">
          <p className="text-[11px] text-slate-400 font-medium">PostgreSQL</p>
          <p className="font-semibold text-slate-700 dark:text-slate-200 mt-0.5 truncate">
            {health?.database || "Checking..."}
          </p>
        </div>

        {/* pgvector */}
        <div className="p-3 rounded-xl bg-slate-50/70 dark:bg-slate-900/60 border border-slate-200/70 dark:border-slate-800/70">
          <p className="text-[11px] text-slate-400 font-medium">pgvector (768d)</p>
          <p className="font-semibold text-slate-700 dark:text-slate-200 mt-0.5 truncate">
            {health?.pgvector || "Checking..."}
          </p>
        </div>

        {/* Ollama */}
        <div className="p-3 rounded-xl bg-slate-50/70 dark:bg-slate-900/60 border border-slate-200/70 dark:border-slate-800/70">
          <p className="text-[11px] text-slate-400 font-medium">Ollama Service</p>
          <p className="font-semibold text-slate-700 dark:text-slate-200 mt-0.5 truncate">
            {health?.ollama || "Checking..."}
          </p>
        </div>

        {/* Models */}
        <div className="p-3 rounded-xl bg-slate-50/70 dark:bg-slate-900/60 border border-slate-200/70 dark:border-slate-800/70">
          <p className="text-[11px] text-slate-400 font-medium">LLM & Embedder</p>
          <p className="font-semibold text-purple-600 dark:text-purple-400 mt-0.5 truncate text-[11px]">
            {health ? `${health.text_model} / ${health.embedding_model}` : "Checking..."}
          </p>
        </div>
      </div>
    </div>
  );
}
