"use client";

import React, { useRef, useState, useEffect } from "react";
import { askQuestion } from "@/lib/api";
import { ChatMessage } from "@/types";
import { CitationCard } from "./CitationCard";
import {
  BotIcon,
  SendIcon,
  SparklesIcon,
  Trash2Icon,
} from "./icons";

const SUGGESTIONS = [
  "What is this document about?",
  "Summarize the key points in this document",
  "What are the main conclusions or findings?",
];

export function ChatSection() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [inputQuestion, setInputQuestion] = useState("");
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading]);

  const handleSubmit = async (questionToAsk?: string) => {
    const question = (questionToAsk || inputQuestion).trim();
    if (!question || loading) return;

    const userMessage: ChatMessage = {
      id: Date.now().toString(),
      role: "user",
      content: question,
      timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
    };

    setMessages((prev) => [...prev, userMessage]);
    setInputQuestion("");
    setLoading(true);

    try {
      const response = await askQuestion(question);
      const assistantMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: response.answer,
        retrieved_chunks: response.retrieved_chunks,
        timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
      };
      setMessages((prev) => [...prev, assistantMessage]);
    } catch (err: any) {
      const errorMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        role: "assistant",
        content: err.message || "Failed to retrieve an answer. Ensure the backend and Ollama are running.",
        timestamp: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
        isError: true,
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  return (
    <div className="rounded-2xl glass-panel shadow-2xl flex flex-col h-[740px] relative overflow-hidden transition-all border border-slate-200/80 dark:border-slate-800/80">
      {/* Decorative top accent gradient */}
      <div className="absolute top-0 left-0 right-0 h-1 bg-gradient-to-r from-indigo-500 via-purple-500 to-pink-500" />

      {/* Header */}
      <div className="p-4 sm:p-5 border-b border-slate-200/80 dark:border-slate-800/80 flex items-center justify-between shrink-0">
        <div className="flex items-center gap-3">
          <div className="p-2.5 rounded-xl bg-gradient-to-tr from-indigo-600 via-purple-600 to-pink-500 text-white shadow-md shadow-purple-500/20">
            <BotIcon className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-base font-bold text-slate-800 dark:text-slate-100 flex items-center gap-2">
              <span>Ask Your Documents</span>
              <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-emerald-100 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800/50">
                qwen3.5:9b
              </span>
            </h2>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Semantic RAG via pgvector cosine similarity
            </p>
          </div>
        </div>

        {messages.length > 0 && (
          <button
            onClick={() => setMessages([])}
            className="text-xs text-slate-400 hover:text-rose-500 p-2 rounded-xl hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors flex items-center gap-1.5"
            title="Clear conversation"
          >
            <Trash2Icon className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">Clear Chat</span>
          </button>
        )}
      </div>

      {/* Messages Stream Area */}
      <div className="flex-1 overflow-y-auto p-4 sm:p-6 space-y-4">
        {messages.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-center max-w-md mx-auto px-4">
            <div className="p-4 rounded-2xl bg-gradient-to-tr from-indigo-500/10 via-purple-500/10 to-pink-500/10 dark:from-indigo-500/20 dark:via-purple-500/20 dark:to-pink-500/20 border border-purple-200/50 dark:border-purple-800/50 mb-4">
              <SparklesIcon className="w-8 h-8 text-purple-600 dark:text-purple-400" />
            </div>
            <h3 className="text-lg font-bold text-slate-800 dark:text-slate-100 mb-1">
              Start Asking Questions
            </h3>
            <p className="text-xs text-slate-500 dark:text-slate-400 mb-6">
              Upload a PDF document and ask any questions. The RAG agent retrieves the most relevant passages from pgvector and synthesizes an answer using local Ollama models.
            </p>

            <div className="w-full space-y-2 text-left">
              <p className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider text-center mb-2">
                Suggested Prompts
              </p>
              {SUGGESTIONS.map((suggestion, i) => (
                <button
                  key={i}
                  onClick={() => handleSubmit(suggestion)}
                  className="w-full p-2.5 rounded-xl bg-slate-50 dark:bg-slate-900/60 hover:bg-purple-50/80 dark:hover:bg-purple-950/40 border border-slate-200/70 dark:border-slate-800/70 hover:border-purple-300 dark:hover:border-purple-800 text-xs text-slate-700 dark:text-slate-300 transition-all text-left flex items-center justify-between group"
                >
                  <span>{suggestion}</span>
                  <span className="text-purple-500 opacity-0 group-hover:opacity-100 transition-opacity">
                    →
                  </span>
                </button>
              ))}
            </div>
          </div>
        ) : (
          messages.map((message) => (
            <div
              key={message.id}
              className={`flex flex-col ${
                message.role === "user" ? "items-end" : "items-start"
              }`}
            >
              <div
                className={`max-w-[85%] rounded-2xl px-4 py-3 shadow-sm ${
                  message.role === "user"
                    ? "bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 text-white rounded-tr-sm"
                    : message.isError
                    ? "bg-rose-50 dark:bg-rose-950/50 text-rose-800 dark:text-rose-200 border border-rose-200 dark:border-rose-900 rounded-tl-sm"
                    : "bg-white dark:bg-slate-900/90 text-slate-800 dark:text-slate-100 border border-slate-200/80 dark:border-slate-800/80 rounded-tl-sm"
                }`}
              >
                <div className="flex items-center justify-between gap-4 mb-1">
                  <span
                    className={`text-[10px] font-bold uppercase tracking-wider ${
                      message.role === "user"
                        ? "text-purple-200"
                        : "text-purple-600 dark:text-purple-400"
                    }`}
                  >
                    {message.role === "user" ? "You" : "RAG Agent"}
                  </span>
                  <span
                    className={`text-[10px] ${
                      message.role === "user"
                        ? "text-purple-200/80"
                        : "text-slate-400"
                    }`}
                  >
                    {message.timestamp}
                  </span>
                </div>

                <div className="text-sm whitespace-pre-wrap leading-relaxed">
                  {message.content}
                </div>

                {/* Retrieved Citations */}
                {message.retrieved_chunks && message.retrieved_chunks.length > 0 && (
                  <div className="mt-3 pt-3 border-t border-slate-200/60 dark:border-slate-800/60 space-y-2">
                    <p className="text-[11px] font-semibold text-slate-500 dark:text-slate-400 flex items-center gap-1.5">
                      <SparklesIcon className="w-3.5 h-3.5 text-purple-500" />
                      <span>Retrieved Context ({message.retrieved_chunks.length} passages):</span>
                    </p>
                    <div className="space-y-1.5">
                      {message.retrieved_chunks.map((chunk, idx) => (
                        <CitationCard key={chunk.id || idx} chunk={chunk} index={idx} />
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          ))
        )}

        {/* Loading Indicator */}
        {loading && (
          <div className="flex items-start gap-3 animate-fadeIn">
            <div className="p-2 rounded-xl bg-purple-100 dark:bg-purple-950/60 text-purple-600 dark:text-purple-300">
              <BotIcon className="w-5 h-5" />
            </div>
            <div className="bg-white dark:bg-slate-900/90 border border-slate-200/80 dark:border-slate-800/80 rounded-2xl rounded-tl-sm px-4 py-3 shadow-sm">
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-purple-600 animate-bounce" />
                <div
                  className="w-2 h-2 rounded-full bg-indigo-600 animate-bounce"
                  style={{ animationDelay: "0.2s" }}
                />
                <div
                  className="w-2 h-2 rounded-full bg-pink-600 animate-bounce"
                  style={{ animationDelay: "0.4s" }}
                />
                <span className="text-xs text-slate-500 dark:text-slate-400 ml-1">
                  Searching pgvector & thinking with Ollama...
                </span>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Box Footer */}
      <div className="p-4 border-t border-slate-200/80 dark:border-slate-800/80 bg-white/60 dark:bg-slate-900/60 backdrop-blur-md shrink-0">
        <div className="relative flex items-center">
          <input
            type="text"
            value={inputQuestion}
            onChange={(e) => setInputQuestion(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Ask a question about the uploaded document..."
            disabled={loading}
            className="w-full pr-12 pl-4 py-3 rounded-xl bg-slate-50 dark:bg-slate-950/80 border border-slate-200 dark:border-slate-800 text-sm text-slate-800 dark:text-slate-100 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-purple-500/50 focus:border-purple-500 transition-all shadow-inner"
          />

          <button
            onClick={() => handleSubmit()}
            disabled={!inputQuestion.trim() || loading}
            className="absolute right-2 p-2 rounded-lg bg-gradient-to-r from-indigo-600 to-purple-600 hover:from-indigo-500 hover:to-purple-500 disabled:opacity-30 disabled:cursor-not-allowed text-white shadow-md shadow-purple-500/20 transition-all"
            title="Send Question"
          >
            <SendIcon className="w-4 h-4" />
          </button>
        </div>
        <div className="flex items-center justify-between mt-2 px-1 text-[11px] text-slate-400">
          <span>Press Enter to send</span>
          <span>Calls FastAPI RAG `/api/ask`</span>
        </div>
      </div>
    </div>
  );
}
