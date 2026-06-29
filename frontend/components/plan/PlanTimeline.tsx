"use client";

import { motion } from "framer-motion";
import { Clock, ArrowRight } from "lucide-react";
import { formatDuration } from "@/lib/utils";
import type { MigrationStep } from "@/lib/types";

interface PlanTimelineProps {
  steps: MigrationStep[];
}

export function PlanTimeline({ steps }: PlanTimelineProps) {
  const totalDuration = steps.reduce((sum, s) => sum + s.estimatedDurationMinutes, 0);

  return (
    <div className="rounded-xl border border-slate-700 bg-slate-800/50 p-6">
      <div className="mb-4 flex items-center justify-between">
        <h3 className="text-base font-semibold text-slate-100">Migration Timeline</h3>
        <div className="flex items-center gap-1.5 text-sm text-slate-400">
          <Clock className="h-4 w-4" />
          <span>Total: {formatDuration(totalDuration)}</span>
        </div>
      </div>

      {/* Horizontal timeline */}
      <div className="relative flex items-center gap-1 overflow-x-auto pb-2">
        {steps.map((step, i) => {
          const widthPercent = Math.max(
            (step.estimatedDurationMinutes / totalDuration) * 100,
            8
          );

          return (
            <motion.div
              key={step.id}
              initial={{ opacity: 0, scaleX: 0 }}
              animate={{ opacity: 1, scaleX: 1 }}
              transition={{ delay: i * 0.08 }}
              className="flex flex-col items-center"
              style={{ flex: `0 0 ${widthPercent}%`, minWidth: "60px" }}
            >
              {/* Bar */}
              <div className="h-8 w-full rounded-md bg-sky-500/30 border border-sky-500/50 flex items-center justify-center">
                <span className="text-[10px] font-medium text-sky-300 truncate px-1">
                  {step.sourceName.split(" ").slice(-1)[0]}
                </span>
              </div>
              {/* Duration */}
              <span className="mt-1 text-[10px] text-slate-500">
                {formatDuration(step.estimatedDurationMinutes)}
              </span>
            </motion.div>
          );
        })}
      </div>
    </div>
  );
}
