"use client";

import React, { useEffect, useState } from "react";
import { useTheme } from "next-themes";
import { MoonIcon, SunIcon } from "./icons";

export function ThemeToggle() {
  const { theme, setTheme, resolvedTheme } = useTheme();
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted) {
    return (
      <div className="w-10 h-10 rounded-xl bg-slate-200/50 dark:bg-slate-800/50 animate-pulse" />
    );
  }

  const isDark = resolvedTheme === "dark";

  return (
    <button
      onClick={() => setTheme(isDark ? "light" : "dark")}
      className="relative p-2.5 rounded-xl bg-white/80 dark:bg-slate-800/80 hover:bg-white dark:hover:bg-slate-800 border border-slate-200/80 dark:border-slate-700/80 shadow-sm hover:shadow transition-all duration-200 text-slate-700 dark:text-slate-200 focus:outline-none focus:ring-2 focus:ring-purple-500/50"
      aria-label="Toggle theme"
      title={`Switch to ${isDark ? "light" : "dark"} mode`}
    >
      <div className="relative w-5 h-5">
        <SunIcon
          className={`w-5 h-5 text-amber-500 absolute inset-0 transition-transform duration-300 ${
            isDark ? "-rotate-90 scale-0" : "rotate-0 scale-100"
          }`}
        />
        <MoonIcon
          className={`w-5 h-5 text-indigo-400 absolute inset-0 transition-transform duration-300 ${
            isDark ? "rotate-0 scale-100" : "rotate-90 scale-0"
          }`}
        />
      </div>
    </button>
  );
}
