"use client";

import { motion, AnimatePresence } from "framer-motion";
import { X, ArrowRight, Link2 } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import type { DependencyEdge, ServiceNode } from "@/lib/types";

interface EdgeInspectorProps {
  edge: DependencyEdge | null;
  nodes: ServiceNode[];
  onClose: () => void;
}

export function EdgeInspector({ edge, nodes, onClose }: EdgeInspectorProps) {
  if (!edge) return null;

  const sourceNode = nodes.find((n) => n.id === edge.sourceId);
  const targetNode = nodes.find((n) => n.id === edge.targetId);

  return (
    <AnimatePresence>
      {edge && (
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          exit={{ opacity: 0, x: 20 }}
          className="absolute right-4 bottom-4 w-72 rounded-xl border border-slate-700 bg-slate-800/95 backdrop-blur-sm shadow-xl"
        >
          <div className="flex items-center justify-between border-b border-slate-700 px-4 py-3">
            <h3 className="text-sm font-semibold text-slate-100">Edge Details</h3>
            <Button variant="ghost" size="icon" onClick={onClose} className="h-7 w-7">
              <X className="h-4 w-4" />
            </Button>
          </div>
          <div className="space-y-3 p-4">
            <div className="flex items-center gap-2">
              <Link2 className="h-4 w-4 text-amber-400" />
              <Badge variant="default">{edge.relationshipType}</Badge>
            </div>
            <div className="flex items-center justify-between gap-2 rounded-lg bg-slate-900/50 px-3 py-2">
              <span className="text-xs text-slate-300 truncate">
                {sourceNode?.name || edge.sourceId}
              </span>
              <ArrowRight className="h-3.5 w-3.5 shrink-0 text-slate-500" />
              <span className="text-xs text-slate-300 truncate">
                {targetNode?.name || edge.targetId}
              </span>
            </div>
            {edge.metadata && Object.keys(edge.metadata).length > 0 && (
              <div className="text-xs text-slate-500">
                <p className="font-medium mb-1">Metadata:</p>
                <pre className="rounded bg-slate-900/50 p-2 text-slate-400 overflow-x-auto">
                  {JSON.stringify(edge.metadata, null, 2)}
                </pre>
              </div>
            )}
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
