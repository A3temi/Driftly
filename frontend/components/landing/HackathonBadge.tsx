"use client";

import { motion } from "framer-motion";
import { Trophy, Check } from "lucide-react";

const CHECKLIST = [
  "End-to-end automation",
  "Ambiguous inputs",
  "External tools",
  "Human-in-the-loop",
  "Production-ready",
];

export default function HackathonBadge() {
  return (
    <section className="relative px-6 py-24">
      <div className="mx-auto max-w-2xl">
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6 }}
          className="relative overflow-hidden rounded-3xl border border-white/10 bg-white/[0.03] p-8 backdrop-blur-xl sm:p-12"
        >
          {/* Background glow */}
          <div className="absolute -top-24 left-1/2 h-48 w-48 -translate-x-1/2 rounded-full bg-yellow-500/10 blur-[80px]" />

          <div className="relative flex flex-col items-center text-center">
            {/* Trophy icon */}
            <motion.div
              animate={{ rotate: [-3, 3, -3] }}
              transition={{ duration: 4, repeat: Infinity }}
              className="mb-6 flex h-16 w-16 items-center justify-center rounded-2xl bg-yellow-500/10"
            >
              <Trophy className="h-8 w-8 text-yellow-400" />
            </motion.div>

            <h3 className="mb-2 text-xl font-bold text-white sm:text-2xl">
              Built for Qwen Cloud Global AI Hackathon 2026
            </h3>
            <p className="mb-8 text-base text-slate-400">
              Track 4: Autopilot Agent
            </p>

            {/* Checklist */}
            <div className="flex flex-wrap justify-center gap-3">
              {CHECKLIST.map((item, i) => (
                <motion.div
                  key={item}
                  initial={{ opacity: 0, scale: 0.9 }}
                  whileInView={{ opacity: 1, scale: 1 }}
                  viewport={{ once: true }}
                  transition={{ duration: 0.3, delay: i * 0.08 }}
                  className="inline-flex items-center gap-1.5 rounded-full border border-green-500/20 bg-green-500/10 px-3 py-1.5 text-xs font-medium text-green-400"
                >
                  <Check className="h-3 w-3" />
                  {item}
                </motion.div>
              ))}
            </div>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
