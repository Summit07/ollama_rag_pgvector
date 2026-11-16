"use client";

import React, { useState } from "react";
import { RetrievedChunk } from "@/types";
import { ChevronDownIcon, ChevronUpIcon, FileTextIcon } from "./icons";

interface CitationCardProps {
  chunk: RetrievedChunk;
  index: number;
}

export function CitationCard({ chunk, index }: CitationCardProps) {
  const [expanded, setExpanded] = useState(false);
  const similarityPct = (chunk.similarity * 100).toFixed(1);

  return (
    <div className="rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200/80 dark:border-slate-800/80 overflow-hidden text-xs transition-all">
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full p-2.5 flex items-center justify-between hover:bg-slate-100/60 dark:hover:bg-slate-800/40 text-left transition-colors"
      >
        <div className="flex items-center gap-2 min-w-0">
          <FileTextIcon className="w-3.5 h-3.5 text-purple-500 shrink-0" />
          <span className="font-semibold text-slate-800 dark:text-slate-200 truncate">
            {chunk.source_file}
          </span>
          <span className="text-slate-400">· Chunk #{chunk.chunk_index}</span>
        </div>

        <div className="flex items-center gap-2 shrink-0">
          <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-gradient-to-r from-emerald-500 to-teal-500 text-white shadow-sm">
            {similarityPct}% match
          </span>
          {expanded ? (
            <ChevronUpIcon className="w-3.5 h-3.5 text-slate-400" />
          ) : (
            <ChevronDownIcon className="w-3.5 h-3.5 text-slate-400" />
          )}
        </div>
      </button>

      {expanded && (
        <div className="px-3 pb-3 pt-1 border-t border-slate-200/60 dark:border-slate-800/60 text-slate-600 dark:text-slate-300 bg-white/50 dark:bg-slate-950/40 whitespace-pre-wrap font-mono text-[11px] leading-relaxed max-h-48 overflow-y-auto">
          {chunk.content}
        </div>
      )}
    </div>
  );
}
