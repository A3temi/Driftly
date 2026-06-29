"use client";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import type { CostComparison } from "@/lib/types";

interface CostChartProps {
  data: CostComparison[];
}

export function CostChart({ data }: CostChartProps) {
  // Group by source service category for chart
  const chartData = data.map((item) => ({
    name: item.sourceService.length > 14
      ? item.sourceService.slice(0, 12) + "…"
      : item.sourceService,
    current: item.currentMonthlyCost,
    projected: item.projectedMonthlyCost,
  }));

  return (
    <div className="rounded-xl border border-slate-700 bg-slate-800/50 p-6">
      <h3 className="mb-4 text-base font-semibold text-slate-100">
        Cost Comparison by Service
      </h3>
      <div className="h-72 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={chartData}
            margin={{ top: 5, right: 20, left: 10, bottom: 5 }}
          >
            <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
            <XAxis
              dataKey="name"
              tick={{ fill: "#94a3b8", fontSize: 12 }}
              axisLine={{ stroke: "#475569" }}
            />
            <YAxis
              tick={{ fill: "#94a3b8", fontSize: 12 }}
              axisLine={{ stroke: "#475569" }}
              tickFormatter={(v) => `$${v}`}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: "#1e293b",
                border: "1px solid #334155",
                borderRadius: "0.5rem",
                color: "#e2e8f0",
              }}
              formatter={(value: number) => [`$${value.toFixed(0)}`, ""]}
            />
            <Legend
              wrapperStyle={{ color: "#cbd5e1" }}
              formatter={(value) =>
                value === "current" ? "Current Cost" : "Projected Cost"
              }
            />
            <Bar
              dataKey="current"
              fill="#f97316"
              radius={[4, 4, 0, 0]}
              name="current"
            />
            <Bar
              dataKey="projected"
              fill="#06b6d4"
              radius={[4, 4, 0, 0]}
              name="projected"
            />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
