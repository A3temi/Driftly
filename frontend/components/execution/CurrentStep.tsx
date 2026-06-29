"use client";

import { motion } from "framer-motion";
import { Loader2, ArrowRight } from "lucide-react";
import { Progress } from "@/components/ui/progress";

interface CurrentStepProps {
  stepName: string;
  sourceName: string;
  targetName: string;
  progress: number;
  statusMessage?: string;
}

export function CurrentStep({
  stepName,
  sourceName,
  targetName,
  progress,
  statusMessage,
}: CurrentStepProps) {
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.98 }}
      animate={{ opacity: 1, scale: 1 }}
      className="rounded-xl border border-sky-500/30 bg-sky-950/20 p-6"
    >
      <div className="flex items-center gap-2 mb-3">
        <Loader2 className="h-4 w-4 animate-spin text-sky-400" />
        <h3 className="text-sm font-semibold text-sky-300">Active Step</h3>
      </div>

      <div className="mb-3">
        <p className="text-lg font-medium text-slate-100">{stepName}</p>
        <div className="mt-1 flex items-center gap-2 text-sm text-slate-400">
          <span>{sourceName}</span>
          <ArrowRight className="h-3.5 w-3.5" />
          <span className="text-emerald-300">{targetName}</span>
        </div>
      </div>

      <div className="space-y-2">
        <div className="flex items-center justify-between text-xs">
          <span className="text-slate-400">
            {statusMessage || "Transferring data..."}
          </span>
          <span className="font-medium text-sky-300">{Math.round(progress)}%</span>
        </div>
        <Progress value={progress} />
      </div>
    </motion.div>
  );
}
