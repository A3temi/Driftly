"use client";

import { motion } from "framer-motion";

interface FloatingBlockProps {
  label: string;
  color: string;
  delay?: number;
  x?: number;
  y?: number;
}

export default function FloatingBlock({ label, color, delay = 0, x = 0, y = 0 }: FloatingBlockProps) {
  return (
    <motion.div
      className="absolute flex items-center justify-center rounded-xl border border-white/10 bg-white/5 px-4 py-3 backdrop-blur-sm"
      style={{ left: `${x}%`, top: `${y}%` }}
      initial={{ opacity: 0, scale: 0.5 }}
      animate={{
        opacity: 1,
        scale: 1,
        y: [0, -8, 0],
      }}
      transition={{
        opacity: { delay, duration: 0.6 },
        scale: { delay, duration: 0.6 },
        y: { delay: delay + 0.6, duration: 3, repeat: Infinity, ease: "easeInOut" },
      }}
    >
      <div className={`h-3 w-3 rounded-full ${color} mr-2`} />
      <span className="text-sm font-medium text-white/90">{label}</span>
    </motion.div>
  );
}
