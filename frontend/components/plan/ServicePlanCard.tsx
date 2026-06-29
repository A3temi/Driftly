"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ChevronDown, ChevronUp, ArrowRight, Undo2, Clock, HardDrive } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { formatDuration } from "@/lib/utils";
import type { MigrationStep } from "@/lib/types";

interface ServicePlanCardProps {
  step: MigrationStep;
  index: number;
}

export function ServicePlanCard({ step, index }: ServicePlanCardProps) {
  const [expanded, setExpanded] = useState(false);

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.05 }}
      className="rounded-xl border border-slate-700 bg-slate-800/50 overflow-hidden"
    >
      {/* Header - always visible */}
      <button
        type="button"
        onClick={() => setExpanded(!expanded)}
        className="flex w-full items-center gap-4 px-5 py-4 text-left hover:bg-slate-800/80 transition-colors"
      >
        <span className="flex h-7 w-7 items-center justify-center rounded-full bg-sky-500/20 text-xs font-bold text-sky-300">
          {step.order}
        </span>
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2">
            <span className="text-sm font-medium text-slate-100 truncate">
              {step.sourceName}
            </span>
            <ArrowRight className="h-3.5 w-3.5 shrink-0 text-slate-500" />
            <span className="text-sm font-medium text-emerald-300 truncate">
              {step.targetName}
            </span>
          </div>
          <p className="text-xs text-slate-500 mt-0.5">{step.transferMethod}</p>
        </div>
        <div className="flex items-center gap-3 shrink-0">
          <div className="flex items-center gap-1 text-xs text-slate-400">
            <Clock className="h-3.5 w-3.5" />
            {formatDuration(step.estimatedDurationMinutes)}
          </div>
          {step.requiresCheckpoint && (
            <Badge variant="warning">checkpoint</Badge>
          )}
          {expanded ? (
            <ChevronUp className="h-4 w-4 text-slate-500" />
          ) : (
            <ChevronDown className="h-4 w-4 text-slate-500" />
          )}
        </div>
      </button>

      {/* Expanded details */}
      <AnimatePresence>
        {expanded && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="border-t border-slate-700"
          >
            <div className="space-y-4 px-5 py-4">
              {/* Transfer method */}
              <div>
                <p className="text-xs font-medium text-slate-400 uppercase mb-1">
                  Transfer Method
                </p>
                <p className="text-sm text-slate-200">{step.transferMethod}</p>
              </div>

              {/* Disk space */}
              {step.diskSpaceGb && (
                <div className="flex items-center gap-2 text-sm">
                  <HardDrive className="h-4 w-4 text-slate-400" />
                  <span className="text-slate-400">Disk space needed:</span>
                  <span className="font-medium text-slate-200">
                    {step.diskSpaceGb} GB
                  </span>
                </div>
              )}

              {/* Rollback steps */}
              {step.rollbackSteps.length > 0 && (
                <div>
                  <div className="flex items-center gap-1.5 mb-2">
                    <Undo2 className="h-3.5 w-3.5 text-amber-400" />
                    <p className="text-xs font-medium text-amber-300">
                      Rollback Steps
                    </p>
                  </div>
                  <ol className="list-decimal list-inside space-y-1 text-xs text-slate-400">
                    {step.rollbackSteps.map((rb, i) => (
                      <li key={i}>{rb}</li>
                    ))}
                  </ol>
                </div>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
}
