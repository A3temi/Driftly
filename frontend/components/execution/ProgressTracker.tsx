"use client";

import { motion } from "framer-motion";
import { Clock, CheckCircle2 } from "lucide-react";
import { Progress } from "@/components/ui/progress";
import { formatDuration } from "@/lib/utils";

interface ProgressTrackerProps {
  percent: number;
  elapsedMinutes: number;
  estimatedTotalMinutes: number;
  completedSteps: number;
  totalSteps: number;
}

export function ProgressTracker({
  percent,
  elapsedMinutes,
  estimatedTotalMinutes,
  completedSteps,
  totalSteps,
}: ProgressTrackerProps) {
  const remainingMinutes = Math.max(estimatedTotalMinutes - elapsedMinutes, 0);

  return (
    <motion.div
      initial={{ opacity: 0, y: -10 }}
      animate={{ opacity: 1, y: 0 }}
      className="rounded-xl border border-slate-700 bg-slate-800/50 p-6"
    >
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <div className="flex h-12 w-12 items-center justify-center rounded-full bg-sky-500/20">
            <span className="text-lg font-bold text-sky-400">{Math.round(percent)}%</span>
          </div>
          <div>
            <p className="text-sm font-medium text-slate-100">Migration in Progress</p>
            <p className="text-xs text-slate-400">
              {completedSteps} of {totalSteps} steps completed
            </p>
          </div>
        </div>
        <div className="flex items-center gap-4 text-sm">
          <div className="flex items-center gap-1.5 text-slate-400">
            <Clock className="h-4 w-4" />
            <span>{formatDuration(elapsedMinutes)} elapsed</span>
          </div>
          <div className="flex items-center gap-1.5 text-slate-400">
            <span>~{formatDuration(remainingMinutes)} remaining</span>
          </div>
        </div>
      </div>
      <Progress value={percent} className="h-3" />
    </motion.div>
  );
}
