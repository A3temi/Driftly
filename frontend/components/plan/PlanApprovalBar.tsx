"use client";

import { motion } from "framer-motion";
import { Check, MessageSquare, Shield } from "lucide-react";
import { Button } from "@/components/ui/button";

interface PlanApprovalBarProps {
  onApprove: () => void;
  onRequestChanges: () => void;
  isApproving?: boolean;
}

export function PlanApprovalBar({
  onApprove,
  onRequestChanges,
  isApproving,
}: PlanApprovalBarProps) {
  return (
    <motion.div
      initial={{ y: 50, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      className="fixed bottom-0 left-0 right-0 z-50 border-t border-slate-700 bg-slate-900/95 backdrop-blur-sm px-6 py-4"
    >
      <div className="mx-auto flex max-w-6xl items-center justify-between">
        <div className="flex items-center gap-2 text-sm text-slate-400">
          <Shield className="h-4 w-4 text-sky-400" />
          <span>Review the migration plan carefully before approving</span>
        </div>
        <div className="flex items-center gap-3">
          <Button
            variant="outline"
            onClick={onRequestChanges}
            className="gap-2"
          >
            <MessageSquare className="h-4 w-4" />
            Request Changes
          </Button>
          <Button
            variant="success"
            onClick={onApprove}
            disabled={isApproving}
            className="gap-2"
          >
            <Check className="h-4 w-4" />
            Approve & Start Migration
          </Button>
        </div>
      </div>
    </motion.div>
  );
}
