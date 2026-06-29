"use client";

import { motion } from "framer-motion";
import { CheckCircle2, SkipForward, XCircle } from "lucide-react";

interface ReportSummaryProps {
  migrated: number;
  skipped: number;
  failed: number;
}

export function ReportSummary({ migrated, skipped, failed }: ReportSummaryProps) {
  const total = migrated + skipped + failed;
  const stats = [
    {
      label: "Migrated",
      count: migrated,
      icon: CheckCircle2,
      color: "text-emerald-400",
      bg: "bg-emerald-500/15",
      border: "border-emerald-500/30",
    },
    {
      label: "Skipped",
      count: skipped,
      icon: SkipForward,
      color: "text-amber-400",
      bg: "bg-amber-500/15",
      border: "border-amber-500/30",
    },
    {
      label: "Failed",
      count: failed,
      icon: XCircle,
      color: "text-red-400",
      bg: "bg-red-500/15",
      border: "border-red-500/30",
    },
  ];

  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
      {stats.map((stat, i) => {
        const Icon = stat.icon;
        return (
          <motion.div
            key={stat.label}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.1 }}
            className={`flex items-center gap-4 rounded-xl border ${stat.border} ${stat.bg} p-5`}
          >
            <Icon className={`h-8 w-8 ${stat.color}`} />
            <div>
              <p className="text-3xl font-bold text-slate-100">{stat.count}</p>
              <p className="text-sm text-slate-400">{stat.label}</p>
            </div>
          </motion.div>
        );
      })}
    </div>
  );
}
