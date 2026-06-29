"use client";

import { motion } from "framer-motion";
import {
  Terminal,
  Search,
  Scan,
  ArrowLeftRight,
  Share2,
  ClipboardList,
  Play,
  FileText,
} from "lucide-react";

const FLOW_STEPS = [
  { icon: Terminal, label: "Connect CLI" },
  { icon: Search, label: "Discover" },
  { icon: Scan, label: "Scan" },
  { icon: ArrowLeftRight, label: "Compare" },
  { icon: Share2, label: "Map Deps" },
  { icon: ClipboardList, label: "Plan" },
  { icon: Play, label: "Execute" },
  { icon: FileText, label: "Report" },
];

export default function FlowDiagram() {
  return (
    <section className="relative px-6 py-32">
      <div className="mx-auto max-w-6xl">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6 }}
          className="mb-16 text-center"
        >
          <h2 className="text-3xl font-bold text-white sm:text-4xl">
            From scan to migration in{" "}
            <span className="bg-gradient-to-r from-cyan-400 to-blue-400 bg-clip-text text-transparent">
              one session
            </span>
          </h2>
        </motion.div>

        {/* Flow steps */}
        <div className="relative flex flex-wrap items-center justify-center gap-3 sm:gap-4">
          {FLOW_STEPS.map((step, i) => (
            <motion.div
              key={step.label}
              initial={{ opacity: 0, scale: 0.8 }}
              whileInView={{ opacity: 1, scale: 1 }}
              viewport={{ once: true, margin: "-20px" }}
              transition={{ duration: 0.4, delay: i * 0.12 }}
              className="group relative flex flex-col items-center gap-2"
            >
              <motion.div
                className="flex h-14 w-14 items-center justify-center rounded-xl border border-white/10 bg-white/[0.03] backdrop-blur-sm transition-all group-hover:border-blue-400/30 group-hover:bg-blue-500/10 sm:h-16 sm:w-16"
                animate={{
                  boxShadow: [
                    "0 0 0px rgba(59, 130, 246, 0)",
                    "0 0 20px rgba(59, 130, 246, 0.3)",
                    "0 0 0px rgba(59, 130, 246, 0)",
                  ],
                }}
                transition={{
                  duration: 2,
                  delay: i * 0.3,
                  repeat: Infinity,
                  repeatDelay: FLOW_STEPS.length * 0.3,
                }}
              >
                <step.icon className="h-6 w-6 text-slate-300 transition-colors group-hover:text-blue-400" />
              </motion.div>
              <span className="text-xs text-slate-400 group-hover:text-white transition-colors">
                {step.label}
              </span>

              {/* Arrow between steps */}
              {i < FLOW_STEPS.length - 1 && (
                <motion.div
                  className="absolute -right-2 top-7 hidden text-white/20 sm:-right-3 sm:block"
                  animate={{ opacity: [0.3, 0.8, 0.3] }}
                  transition={{ duration: 1.5, delay: i * 0.15, repeat: Infinity }}
                >
                  <span className="text-xs">→</span>
                </motion.div>
              )}
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}
