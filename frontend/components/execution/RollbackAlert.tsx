"use client";

import { motion } from "framer-motion";
import { AlertTriangle, Undo2, X } from "lucide-react";
import { Button } from "@/components/ui/button";

interface RollbackAlertProps {
  stepName: string;
  reason: string;
  onDismiss?: () => void;
  visible?: boolean;
}

export function RollbackAlert({
  stepName,
  reason,
  onDismiss,
  visible = true,
}: RollbackAlertProps) {
  if (!visible) return null;

  return (
    <motion.div
      initial={{ opacity: 0, y: -10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -10 }}
      className="flex items-start gap-3 rounded-xl border border-red-500/40 bg-red-950/30 px-5 py-4"
    >
      <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-red-500/20">
        <AlertTriangle className="h-4 w-4 text-red-400" />
      </div>
      <div className="flex-1">
        <div className="flex items-center gap-2">
          <Undo2 className="h-3.5 w-3.5 text-red-400" />
          <p className="text-sm font-medium text-red-200">
            Rollback triggered for "{stepName}"
          </p>
        </div>
        <p className="mt-1 text-xs text-red-300/70">{reason}</p>
      </div>
      {onDismiss && (
        <Button
          variant="ghost"
          size="icon"
          onClick={onDismiss}
          className="h-7 w-7 shrink-0 text-red-400 hover:text-red-300"
        >
          <X className="h-4 w-4" />
        </Button>
      )}
    </motion.div>
  );
}
