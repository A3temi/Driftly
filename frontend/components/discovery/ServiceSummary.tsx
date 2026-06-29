"use client";

import {
  Server,
  Database,
  HardDrive,
  Globe,
  Zap,
  Container,
} from "lucide-react";
import type { ServiceInfo, ServiceCategory } from "@/lib/types";

const categoryConfig: Record<
  ServiceCategory,
  { icon: React.ElementType; label: string; color: string }
> = {
  compute: { icon: Server, label: "Compute", color: "text-blue-400" },
  storage: { icon: HardDrive, label: "Storage", color: "text-green-400" },
  database: { icon: Database, label: "Database", color: "text-purple-400" },
  networking: { icon: Globe, label: "Networking", color: "text-amber-400" },
  serverless: { icon: Zap, label: "Serverless", color: "text-pink-400" },
  container: { icon: Container, label: "Container", color: "text-cyan-400" },
};

interface ServiceSummaryProps {
  services: ServiceInfo[];
}

export function ServiceSummary({ services }: ServiceSummaryProps) {
  // Group services by category
  const grouped = services.reduce(
    (acc, svc) => {
      const cat = svc.category;
      if (!acc[cat]) acc[cat] = [];
      acc[cat].push(svc);
      return acc;
    },
    {} as Record<ServiceCategory, ServiceInfo[]>
  );

  const categories = Object.entries(grouped) as [ServiceCategory, ServiceInfo[]][];

  return (
    <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6">
      {categories.map(([category, items]) => {
        const config = categoryConfig[category];
        const Icon = config.icon;

        return (
          <div
            key={category}
            className="flex flex-col items-center gap-2 rounded-xl border border-slate-700 bg-slate-800/50 p-4"
          >
            <Icon className={`h-6 w-6 ${config.color}`} />
            <span className="text-xs font-medium text-slate-400">{config.label}</span>
            <span className="text-2xl font-bold text-slate-100">{items.length}</span>
          </div>
        );
      })}
    </div>
  );
}
