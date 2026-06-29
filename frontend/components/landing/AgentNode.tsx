"use client";

import { motion } from "framer-motion";

interface AgentNodeProps {
  name: string;
  role: string;
  delay?: number;
  isOrchestrator?: boolean;
}

export default function AgentNode({ name, role, delay = 0, isOrchestrator = false }: AgentNodeProps) {
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.7 }}
      whileInView={{ opacity: 1, scale: 1 }}
      viewport={{ once: true, margin: "-30px" }}
      transition={{ duration: 0.5, delay }}
      whileHover={{ scale: 1.08 }}
      className="group relative"
    >
      <div
        className={`relative flex flex-col items-center gap-2 rounded-2xl border p-4 backdrop-blur-md transition-all ${
          isOrchestrator
            ? "border-blue-400/30 bg-blue-500/10 shadow-lg shadow-blue-500/10"
            : "border-white/10 bg-white/[0.03] hover:border-white/20 hover:bg-white/[0.06]"
        }`}
      >
        {/* Pulse glow */}
        <motion.div
          className={`absolute inset-0 rounded-2xl ${isOrchestrator ? "bg-blue-500/10" : "bg-white/5"}`}
          animate={{ opacity: [0.3, 0.6, 0.3] }}
          transition={{ duration: 2, repeat: Infinity, delay }}
        />
        
        <span className={`relative text-sm font-bold ${isOrchestrator ? "text-blue-300" : "text-white"}`}>
          {name}
        </span>
        <span className="relative text-xs text-slate-400">{role}</span>
      </div>
    </motion.div>
  );
}
