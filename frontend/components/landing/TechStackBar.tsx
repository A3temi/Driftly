"use client";

import { motion } from "framer-motion";

const TECH_STACK = [
  { name: "LangGraph", color: "group-hover:text-green-400" },
  { name: "Qwen Cloud", color: "group-hover:text-blue-400" },
  { name: "Neo4j", color: "group-hover:text-sky-400" },
  { name: "Next.js", color: "group-hover:text-white" },
  { name: "Alibaba Cloud", color: "group-hover:text-orange-400" },
];

export default function TechStackBar() {
  return (
    <section className="relative px-6 py-20">
      <div className="mx-auto max-w-4xl">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6 }}
          className="flex flex-col items-center gap-8"
        >
          <span className="text-sm font-medium uppercase tracking-wider text-slate-500">
            Powered by
          </span>

          <div className="flex flex-wrap items-center justify-center gap-8 sm:gap-12">
            {TECH_STACK.map((tech, i) => (
              <motion.div
                key={tech.name}
                initial={{ opacity: 0 }}
                whileInView={{ opacity: 1 }}
                viewport={{ once: true }}
                transition={{ duration: 0.4, delay: i * 0.1 }}
                className="group cursor-default"
              >
                <span
                  className={`text-lg font-semibold text-slate-600 transition-colors duration-300 ${tech.color}`}
                >
                  {tech.name}
                </span>
              </motion.div>
            ))}
          </div>
        </motion.div>
      </div>
    </section>
  );
}
