"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ChevronDown, ChevronUp, Clipboard, CheckCircle2 } from "lucide-react";
import { Button } from "@/components/ui/button";

interface ManualStep {
  serviceName: string;
  steps: string[];
}

interface ManualStepsCardProps {
  manualSteps: ManualStep[];
}

export function ManualStepsCard({ manualSteps }: ManualStepsCardProps) {
  const [expandedIndex, setExpandedIndex] = useState<number | null>(null);

  if (manualSteps.length === 0) return null;

  return (
    <div className="rounded-xl border border-amber-500/30 bg-amber-950/20 p-6">
      <h3 className="text-base font-semibold text-amber-200 mb-4">
        Manual Steps Required ({manualSteps.length})
      </h3>
      <div className="space-y-2">
        {manualSteps.map((item, i) => (
          <div
            key={i}
            className="rounded-lg border border-amber-500/20 bg-slate-900/50 overflow-hidden"
          >
            <button
              type="button"
              onClick={() => setExpandedIndex(expandedIndex === i ? null : i)}
              className="flex w-full items-center justify-between px-4 py-3 text-left hover:bg-slate-800/50 transition-colors"
            >
              <span className="text-sm font-medium text-slate-200">
                {item.serviceName}
              </span>
              {expandedIndex === i ? (
                <ChevronUp className="h-4 w-4 text-slate-500" />
              ) : (
                <ChevronDown className="h-4 w-4 text-slate-500" />
              )}
            </button>

            <AnimatePresence>
              {expandedIndex === i && (
                <motion.div
                  initial={{ height: 0, opacity: 0 }}
                  animate={{ height: "auto", opacity: 1 }}
                  exit={{ height: 0, opacity: 0 }}
                  className="border-t border-amber-500/20"
                >
                  <ol className="list-decimal list-inside space-y-2 px-4 py-3 text-sm text-slate-300">
                    {item.steps.map((step, j) => (
                      <li key={j} className="leading-relaxed">
                        {step}
                      </li>
                    ))}
                  </ol>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        ))}
      </div>
    </div>
  );
}
