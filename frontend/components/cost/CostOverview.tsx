"use client";

import { motion } from "framer-motion";
import { TrendingDown, DollarSign, ArrowDown } from "lucide-react";
import { formatCurrency, formatPercent } from "@/lib/utils";

interface CostOverviewProps {
  totalCurrent: number;
  totalProjected: number;
  totalSavings: number;
  totalSavingsPercent: number;
}

export function CostOverview({
  totalCurrent,
  totalProjected,
  totalSavings,
  totalSavingsPercent,
}: CostOverviewProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: -10 }}
      animate={{ opacity: 1, y: 0 }}
      className="relative overflow-hidden rounded-xl border border-emerald-500/30 bg-gradient-to-r from-emerald-950/50 to-slate-900/80 p-8"
    >
      {/* Background decoration */}
      <div className="absolute -right-8 -top-8 h-32 w-32 rounded-full bg-emerald-500/10 blur-3xl" />

      <div className="relative flex flex-col items-center gap-4 text-center sm:flex-row sm:justify-between sm:text-left">
        {/* Main savings number */}
        <div>
          <div className="flex items-center gap-2">
            <TrendingDown className="h-6 w-6 text-emerald-400" />
            <span className="text-sm font-medium text-emerald-300">
              Estimated Monthly Savings
            </span>
          </div>
          <p className="mt-2 text-4xl font-bold text-slate-100">
            Save {formatCurrency(totalSavings)}/mo{" "}
            <span className="text-2xl text-emerald-400">
              ({formatPercent(totalSavingsPercent)})
            </span>
          </p>
        </div>

        {/* Current vs Projected */}
        <div className="flex gap-6">
          <div className="text-center">
            <p className="text-xs font-medium text-slate-500 uppercase">Current</p>
            <p className="mt-1 text-xl font-semibold text-slate-300">
              {formatCurrency(totalCurrent)}/mo
            </p>
          </div>
          <div className="flex items-center">
            <ArrowDown className="h-5 w-5 text-emerald-400 rotate-[-90deg]" />
          </div>
          <div className="text-center">
            <p className="text-xs font-medium text-slate-500 uppercase">Projected</p>
            <p className="mt-1 text-xl font-semibold text-emerald-300">
              {formatCurrency(totalProjected)}/mo
            </p>
          </div>
        </div>
      </div>
    </motion.div>
  );
}
