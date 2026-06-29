"use client";

import { motion } from "framer-motion";
import { Star } from "lucide-react";

const GITHUB_URL = "https://github.com/your-username/driftly";

export default function GitHubButton({ className = "" }: { className?: string }) {
  return (
    <motion.a
      href={GITHUB_URL}
      target="_blank"
      rel="noopener noreferrer"
      className={`relative inline-flex items-center gap-2 rounded-full border border-yellow-500/30 bg-yellow-500/10 px-5 py-2.5 text-sm font-medium text-yellow-300 transition-colors hover:bg-yellow-500/20 hover:text-yellow-200 ${className}`}
      whileHover={{ scale: 1.05 }}
      whileTap={{ scale: 0.95 }}
    >
      {/* Glow pulse */}
      <span className="absolute inset-0 rounded-full animate-pulse bg-yellow-500/5" />
      <Star className="h-4 w-4 fill-yellow-400 text-yellow-400" />
      <span className="relative">GitHub</span>
    </motion.a>
  );
}
