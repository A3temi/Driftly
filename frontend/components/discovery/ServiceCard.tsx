"use client";

import { motion } from "framer-motion";
import {
  Server,
  Database,
  HardDrive,
  Globe,
  Zap,
  Container,
} from "lucide-react";
import { Badge } from "@/components/ui/badge";
import type { ServiceInfo, ServiceCategory, ServiceStatus } from "@/lib/types";

const categoryIcons: Record<ServiceCategory, React.ElementType> = {
  compute: Server,
  storage: HardDrive,
  database: Database,
  networking: Globe,
  serverless: Zap,
  container: Container,
};

const statusVariant: Record<ServiceStatus, "success" | "warning" | "error" | "secondary"> = {
  active: "success",
  inactive: "secondary",
  degraded: "warning",
  unknown: "secondary",
};

interface ServiceCardProps {
  service: ServiceInfo;
  index?: number;
}

export function ServiceCard({ service, index = 0 }: ServiceCardProps) {
  const Icon = categoryIcons[service.category] || Server;

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.05 }}
      className="flex items-center gap-4 rounded-lg border border-slate-700 bg-slate-800/50 px-4 py-3 transition-colors hover:bg-slate-800/80"
    >
      <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-slate-700/50">
        <Icon className="h-5 w-5 text-sky-400" />
      </div>
      <div className="min-w-0 flex-1">
        <p className="truncate text-sm font-medium text-slate-100">{service.name}</p>
        <p className="text-xs text-slate-400">
          {service.type} · {service.region}
        </p>
      </div>
      <Badge variant={statusVariant[service.status]}>{service.status}</Badge>
    </motion.div>
  );
}
