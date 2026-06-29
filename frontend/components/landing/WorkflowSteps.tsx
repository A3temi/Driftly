"use client";

import { motion } from "framer-motion";
import { Search, DollarSign, ClipboardList, Truck } from "lucide-react";

const STEPS = [
  { icon: Search, title: "Scan", description: "Discover", color: "text-cyan-400 bg-cyan-500/10" },
  { icon: DollarSign, title: "Price", description: "Compare", color: "text-green-400 bg-green-500/10" },
  { icon: ClipboardList, title: "Plan", description: "Strategize", color: "text-purple-400 bg-purple-500/10" },
  { icon: Truck, title: "Move", description: "Execute", color: "text-blue-400 bg-blue-500/10" },
];

export default function WorkflowSteps() {
  return (
    <section id="workflow" className="relative px-6 py-32">
      <div className="mx-auto max-w-4xl">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6 }}
          className="mb-16 text-center"
        >
          <h2 className="text-3xl font-bold text-white sm:text-4xl">
            Migrate in{" "}
            <span className="bg-gradient-to-r from-blue-400 to-cyan-400 bg-clip-text text-transparent">
              4 steps
            </span>
          </h2>
        </motion.div>

        {/* Steps grid with SVG connectors */}
        <div className="relative">
          {/* Grid of step cards */}
          <div className="grid grid-cols-2 gap-y-8 sm:grid-cols-4 sm:gap-x-16">
            {STEPS.map((step, i) => (
              <motion.div
                key={step.title}
                initial={{ opacity: 0, y: 40 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true, margin: "-30px" }}
                transition={{ duration: 0.5, delay: i * 0.15 }}
                className="group relative flex flex-col items-center gap-4 rounded-2xl border border-white/10 bg-white/[0.03] p-6 text-center backdrop-blur-sm transition-all hover:border-white/20 hover:bg-white/[0.06]"
              >
                {/* Step number */}
                <span className="absolute -top-3 left-1/2 -translate-x-1/2 rounded-full border border-white/10 bg-slate-900 px-3 py-0.5 text-xs font-medium text-slate-400">
                  {i + 1}
                </span>

                <div className={`flex h-14 w-14 items-center justify-center rounded-xl ${step.color}`}>
                  <step.icon className="h-7 w-7" />
                </div>
                <h3 className="text-lg font-semibold text-white">{step.title}</h3>
                <p className="text-sm text-slate-400">{step.description}</p>
              </motion.div>
            ))}
          </div>

          {/* SVG connector arrows — overlaid, perfectly centered in the gaps */}
          <div className="pointer-events-none absolute inset-0 hidden sm:block">
            {/* Arrow 1: between step 1 and 2 */}
            <svg className="absolute" style={{ left: "calc(25% - 12px)", top: "50%", transform: "translateY(-50%)" }} width="24" height="24" viewBox="0 0 24 24" fill="none">
              <path d="M5 12h14m0 0l-4-4m4 4l-4 4" stroke="rgba(255,255,255,0.3)" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
            {/* Arrow 2: between step 2 and 3 */}
            <svg className="absolute" style={{ left: "calc(50% - 12px)", top: "50%", transform: "translateY(-50%)" }} width="24" height="24" viewBox="0 0 24 24" fill="none">
              <path d="M5 12h14m0 0l-4-4m4 4l-4 4" stroke="rgba(255,255,255,0.3)" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
            {/* Arrow 3: between step 3 and 4 */}
            <svg className="absolute" style={{ left: "calc(75% - 12px)", top: "50%", transform: "translateY(-50%)" }} width="24" height="24" viewBox="0 0 24 24" fill="none">
              <path d="M5 12h14m0 0l-4-4m4 4l-4 4" stroke="rgba(255,255,255,0.3)" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
            </svg>
          </div>
        </div>
      </div>
    </section>
  );
}
