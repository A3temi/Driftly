"use client";

import { motion, AnimatePresence } from "framer-motion";
import { X, Server, MapPin, Tag, Activity } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import type { ServiceNode } from "@/lib/types";

interface NodeInspectorProps {
  node: ServiceNode | null;
  onClose: () => void;
}

export function NodeInspector({ node, onClose }: NodeInspectorProps) {
  return (
    <AnimatePresence>
      {node && (
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          exit={{ opacity: 0, x: 20 }}
          className="absolute right-4 top-4 w-72 rounded-xl border border-slate-700 bg-slate-800/95 backdrop-blur-sm shadow-xl"
        >
          <div className="flex items-center justify-between border-b border-slate-700 px-4 py-3">
            <h3 className="text-sm font-semibold text-slate-100">Node Details</h3>
            <Button variant="ghost" size="icon" onClick={onClose} className="h-7 w-7">
              <X className="h-4 w-4" />
            </Button>
          </div>
          <div className="space-y-3 p-4">
            <div className="flex items-center gap-2">
              <Server className="h-4 w-4 text-sky-400" />
              <span className="text-sm font-medium text-slate-100">{node.name}</span>
            </div>
            <div className="space-y-2 text-sm">
              <div className="flex items-center gap-2 text-slate-400">
                <Tag className="h-3.5 w-3.5" />
                <span>Type: </span>
                <span className="text-slate-200">{node.serviceType}</span>
              </div>
              <div className="flex items-center gap-2 text-slate-400">
                <MapPin className="h-3.5 w-3.5" />
                <span>Region: </span>
                <span className="text-slate-200">{node.region}</span>
              </div>
              <div className="flex items-center gap-2 text-slate-400">
                <Activity className="h-3.5 w-3.5" />
                <span>Status: </span>
                <Badge
                  variant={
                    node.status === "active"
                      ? "success"
                      : node.status === "degraded"
                      ? "warning"
                      : "secondary"
                  }
                >
                  {node.status}
                </Badge>
              </div>
              {node.size && (
                <div className="flex items-center gap-2 text-slate-400">
                  <span className="ml-5">Size: </span>
                  <span className="text-slate-200">{node.size}</span>
                </div>
              )}
            </div>
            <div className="pt-2 text-xs text-slate-500">
              Category: <span className="capitalize text-slate-400">{node.category}</span>
            </div>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
