"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { Filter } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import type { ServiceReport, MigrationStatus } from "@/lib/types";

interface ServiceStatusListProps {
  services: ServiceReport[];
}

const statusVariant: Record<MigrationStatus, "success" | "warning" | "error"> = {
  migrated: "success",
  skipped: "warning",
  failed: "error",
};

type StatusFilter = "all" | MigrationStatus;

export function ServiceStatusList({ services }: ServiceStatusListProps) {
  const [filter, setFilter] = useState<StatusFilter>("all");

  const filtered =
    filter === "all" ? services : services.filter((s) => s.status === filter);

  const filters: { value: StatusFilter; label: string }[] = [
    { value: "all", label: "All" },
    { value: "migrated", label: "Migrated" },
    { value: "skipped", label: "Skipped" },
    { value: "failed", label: "Failed" },
  ];

  return (
    <div className="rounded-xl border border-slate-700 bg-slate-800/50 p-6">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-base font-semibold text-slate-100">Service Details</h3>
        <div className="flex items-center gap-1">
          <Filter className="h-3.5 w-3.5 text-slate-500 mr-1" />
          {filters.map((f) => (
            <Button
              key={f.value}
              size="sm"
              variant={filter === f.value ? "default" : "ghost"}
              onClick={() => setFilter(f.value)}
              className="h-7 px-2.5 text-xs"
            >
              {f.label}
            </Button>
          ))}
        </div>
      </div>

      <div className="space-y-2">
        {filtered.map((service, i) => (
          <motion.div
            key={service.serviceId}
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: i * 0.03 }}
            className="flex items-center justify-between rounded-lg border border-slate-700/50 bg-slate-900/40 px-4 py-3"
          >
            <div className="min-w-0 flex-1">
              <p className="text-sm font-medium text-slate-100 truncate">
                {service.sourceName}
              </p>
              {service.targetName && (
                <p className="text-xs text-slate-500">→ {service.targetName}</p>
              )}
              {service.failureReason && (
                <p className="text-xs text-red-400 mt-0.5">{service.failureReason}</p>
              )}
              {service.skipReason && (
                <p className="text-xs text-amber-400 mt-0.5">{service.skipReason}</p>
              )}
            </div>
            <Badge variant={statusVariant[service.status]}>{service.status}</Badge>
          </motion.div>
        ))}
        {filtered.length === 0 && (
          <p className="text-center text-sm text-slate-500 py-4">
            No services match the selected filter
          </p>
        )}
      </div>
    </div>
  );
}
