"use client";

import { motion } from "framer-motion";
import AgentNode from "./AgentNode";

const TOP_ROW = [
  { name: "Discovery", role: "Scans infrastructure" },
  { name: "Cost", role: "Compares pricing" },
  { name: "Infrastructure", role: "Maps dependencies" },
  { name: "Planner", role: "Creates strategy" },
];

const BOTTOM_ROW = [
  { name: "Executor", role: "Runs migration" },
  { name: "Reporter", role: "Generates reports" },
  { name: "CLI", role: "Manages tooling" },
];

export default function AgentArchitecture() {
  return (
    <section id="agents" className="relative px-6 py-32">
      <div className="mx-auto max-w-5xl">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6 }}
          className="mb-16 text-center"
        >
          <h2 className="text-3xl font-bold text-white sm:text-4xl">
            7 AI Agents.{" "}
            <span className="bg-gradient-to-r from-blue-400 to-cyan-400 bg-clip-text text-transparent">
              One mission.
            </span>
          </h2>
          <p className="mt-4 text-slate-400">
            Specialized agents collaborate through a central orchestrator
          </p>
        </motion.div>

        {/* Architecture diagram */}
        <div className="flex flex-col items-center">
          {/* Orchestrator node */}
          <AgentNode
            name="Orchestrator"
            role="Coordinates all agents"
            isOrchestrator
            delay={0}
          />

          {/* Vertical line from orchestrator */}
          <motion.div
            initial={{ scaleY: 0 }}
            whileInView={{ scaleY: 1 }}
            viewport={{ once: true }}
            transition={{ duration: 0.4, delay: 0.3 }}
            className="h-8 w-px origin-top bg-gradient-to-b from-blue-400/60 to-white/30"
          />

          {/* Horizontal bus line spanning the top row width */}
          <motion.div
            initial={{ scaleX: 0 }}
            whileInView={{ scaleX: 1 }}
            viewport={{ once: true }}
            transition={{ duration: 0.5, delay: 0.5 }}
            className="h-px w-full max-w-2xl bg-white/25"
          />

          {/* Top row: 4 agents with vertical connectors */}
          <div className="grid w-full max-w-2xl grid-cols-4 gap-3 sm:gap-4">
            {TOP_ROW.map((agent, i) => (
              <motion.div
                key={agent.name}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.4, delay: 0.6 + i * 0.1 }}
                className="flex flex-col items-center"
              >
                {/* Vertical connector from bus to node */}
                <div className="h-4 w-px bg-white/25" />
                <AgentNode
                  name={agent.name}
                  role={agent.role}
                  delay={0.6 + i * 0.1}
                />
              </motion.div>
            ))}
          </div>

          {/* Bottom row: 3 agents centered, wider cards */}
          <div className="mt-4 grid w-full max-w-xl grid-cols-3 gap-3 sm:gap-4">
            {BOTTOM_ROW.map((agent, i) => (
              <motion.div
                key={agent.name}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.4, delay: 1.0 + i * 0.1 }}
                className="flex flex-col items-center"
              >
                <AgentNode
                  name={agent.name}
                  role={agent.role}
                  delay={1.0 + i * 0.1}
                />
              </motion.div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
