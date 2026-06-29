"use client";

import { motion } from "framer-motion";
import { CheckCircle2, Circle, Loader2, PauseCircle } from "lucide-react";

export type StepStatus = "completed" | "running" | "paused" | "pending";

export interface TimelineStep {
  id: string;
  name: string;
  status: StepStatus;
  duration?: string;
}

interface StepTimelineProps {
  steps: TimelineStep[];
  activeStepId?: string;
}

function StepIcon({ status }: { status: StepStatus }) {
  switch (status) {
    case "completed":
      return <CheckCircle2 className="h-5 w-5 text-emerald-400" />;
    case "running":
      return <Loader2 className="h-5 w-5 animate-spin text-sky-400" />;
    case "paused":
      return <PauseCircle className="h-5 w-5 text-amber-400" />;
    default:
      return <Circle className="h-5 w-5 text-slate-600" />;
  }
}

export function StepTimeline({ steps, activeStepId }: StepTimelineProps) {
  return (
    <div className="rounded-xl border border-slate-700 bg-slate-800/50 p-6">
      <h3 className="text-base font-semibold text-slate-100 mb-4">Steps</h3>
      <div className="space-y-1">
        {steps.map((step, i) => (
          <motion.div
            key={step.id}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.05 }}
            className={`flex items-center gap-3 rounded-lg px-3 py-2.5 transition-colors ${
              step.id === activeStepId
                ? "bg-sky-500/10 border border-sky-500/30"
                : "hover:bg-slate-700/30"
            }`}
          >
            <StepIcon status={step.status} />
            <span
              className={`flex-1 text-sm ${
                step.status === "completed"
                  ? "text-slate-400 line-through"
                  : step.status === "running"
                  ? "text-slate-100 font-medium"
                  : "text-slate-400"
              }`}
            >
              {step.name}
            </span>
            {step.duration && (
              <span className="text-xs text-slate-500">{step.duration}</span>
            )}
          </motion.div>
        ))}
      </div>
    </div>
  );
}
