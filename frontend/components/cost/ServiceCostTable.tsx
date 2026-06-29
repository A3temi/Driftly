"use client";

import { useState } from "react";
import { ArrowUpDown, ArrowUp, ArrowDown } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { formatCurrency, formatPercent } from "@/lib/utils";
import type { CostComparison } from "@/lib/types";

interface ServiceCostTableProps {
  data: CostComparison[];
}

type SortKey = "sourceService" | "currentMonthlyCost" | "projectedMonthlyCost" | "savingsAmount" | "savingsPercent";

export function ServiceCostTable({ data }: ServiceCostTableProps) {
  const [sortKey, setSortKey] = useState<SortKey>("savingsAmount");
  const [sortDir, setSortDir] = useState<"asc" | "desc">("desc");

  const handleSort = (key: SortKey) => {
    if (sortKey === key) {
      setSortDir(sortDir === "asc" ? "desc" : "asc");
    } else {
      setSortKey(key);
      setSortDir("desc");
    }
  };

  const sorted = [...data].sort((a, b) => {
    const aVal = a[sortKey];
    const bVal = b[sortKey];
    if (typeof aVal === "string" && typeof bVal === "string") {
      return sortDir === "asc"
        ? aVal.localeCompare(bVal)
        : bVal.localeCompare(aVal);
    }
    return sortDir === "asc"
      ? (aVal as number) - (bVal as number)
      : (bVal as number) - (aVal as number);
  });

  function SortIcon({ column }: { column: SortKey }) {
    if (sortKey !== column) return <ArrowUpDown className="h-3 w-3 text-slate-500" />;
    return sortDir === "asc" ? (
      <ArrowUp className="h-3 w-3 text-sky-400" />
    ) : (
      <ArrowDown className="h-3 w-3 text-sky-400" />
    );
  }

  return (
    <div className="rounded-xl border border-slate-700 bg-slate-800/50 overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-slate-700 bg-slate-900/50">
              {([
                ["sourceService", "Service"],
                ["currentMonthlyCost", "Current"],
                ["projectedMonthlyCost", "Projected"],
                ["savingsAmount", "Savings"],
                ["savingsPercent", "%"],
              ] as [SortKey, string][]).map(([key, label]) => (
                <th key={key} className="px-4 py-3 text-left">
                  <button
                    onClick={() => handleSort(key)}
                    className="flex items-center gap-1 text-xs font-medium uppercase text-slate-400 hover:text-slate-200"
                  >
                    {label} <SortIcon column={key} />
                  </button>
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-700/50">
            {sorted.map((row) => (
              <tr
                key={row.serviceId}
                className="hover:bg-slate-700/30 transition-colors"
              >
                <td className="px-4 py-3">
                  <div>
                    <p className="font-medium text-slate-100">{row.sourceService}</p>
                    <p className="text-xs text-slate-500">{row.targetService}</p>
                  </div>
                </td>
                <td className="px-4 py-3 text-slate-300">
                  {formatCurrency(row.currentMonthlyCost)}
                </td>
                <td className="px-4 py-3 text-slate-300">
                  {formatCurrency(row.projectedMonthlyCost)}
                </td>
                <td className="px-4 py-3">
                  <span className="font-medium text-emerald-400">
                    {formatCurrency(row.savingsAmount)}
                  </span>
                </td>
                <td className="px-4 py-3">
                  <Badge
                    variant={row.savingsPercent > 20 ? "success" : "secondary"}
                  >
                    {formatPercent(row.savingsPercent)}
                  </Badge>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
