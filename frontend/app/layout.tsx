import type { Metadata } from "next";
import "./globals.css";
import { Providers } from "./providers";

export const metadata: Metadata = {
  title: "RAG Studio - Next.js 16 + FastAPI + pgvector + Ollama",
  description:
    "AI-powered Retrieval-Augmented Generation (RAG) platform with FastAPI, PostgreSQL pgvector, and Ollama.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className="min-h-screen bg-slate-50 dark:bg-[#090d16] text-slate-900 dark:text-slate-100 antialiased selection:bg-purple-500 selection:text-white transition-colors duration-300">
        <Providers>
          {/* Ambient Background Gradient Orbs */}
          <div className="fixed inset-0 overflow-hidden pointer-events-none -z-10">
            <div className="absolute -top-40 -left-40 w-96 h-96 bg-gradient-to-tr from-indigo-500/15 via-purple-500/20 to-pink-500/10 rounded-full blur-3xl animate-pulse-slow" />
            <div className="absolute top-1/2 -right-40 w-[30rem] h-[30rem] bg-gradient-to-bl from-teal-400/10 via-indigo-500/15 to-purple-600/15 rounded-full blur-3xl animate-pulse-slow" />
            <div className="absolute -bottom-40 left-1/3 w-96 h-96 bg-gradient-to-t from-pink-500/10 via-purple-500/15 to-indigo-500/10 rounded-full blur-3xl" />
          </div>

          {children}
        </Providers>
      </body>
    </html>
  );
}
