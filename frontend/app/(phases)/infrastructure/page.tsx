"use client";

import { useState, useRef, useCallback } from "react";
import { ArrowRight } from "lucide-react";
import { Button } from "@/components/ui/button";
import { GraphCanvas } from "@/components/infrastructure/GraphCanvas";
import { NodeInspector } from "@/components/infrastructure/NodeInspector";
import { EdgeInspector } from "@/components/infrastructure/EdgeInspector";
import { GraphControls } from "@/components/infrastructure/GraphControls";
import { usePhaseNavigation } from "@/hooks/usePhaseNavigation";
import type { ServiceNode, DependencyEdge } from "@/lib/types";

// Mock infrastructure graph data
const mockNodes: ServiceNode[] = [
  { id: "n1", name: "api-server", serviceType: "Compute Engine", category: "compute", region: "us-central1", status: "active", size: "e2-medium" },
  { id: "n2", name: "postgres-db", serviceType: "Cloud SQL", category: "database", region: "us-central1", status: "active", size: "db-g1-small" },
  { id: "n3", name: "redis-cache", serviceType: "Memorystore", category: "database", region: "us-central1", status: "active" },
  { id: "n4", name: "media-bucket", serviceType: "Cloud Storage", category: "storage", region: "us-multi", status: "active" },
  { id: "n5", name: "k8s-cluster", serviceType: "GKE", category: "container", region: "us-central1", status: "active" },
  { id: "n6", name: "api-gateway", serviceType: "Cloud Endpoints", category: "networking", region: "global", status: "active" },
  { id: "n7", name: "image-processor", serviceType: "Cloud Functions", category: "serverless", region: "us-central1", status: "active" },
  { id: "n8", name: "worker-pool", serviceType: "Compute Engine", category: "compute", region: "us-east1", status: "active", size: "n2-standard-4" },
  { id: "n9", name: "cdn-frontend", serviceType: "Cloud CDN", category: "networking", region: "global", status: "active" },
  { id: "n10", name: "logs-bucket", serviceType: "Cloud Storage", category: "storage", region: "us-central1", status: "active" },
];

const mockEdges: DependencyEdge[] = [
  { id: "e1", sourceId: "n6", targetId: "n1", relationshipType: "network" },
  { id: "e2", sourceId: "n1", targetId: "n2", relationshipType: "data_flow" },
  { id: "e3", sourceId: "n1", targetId: "n3", relationshipType: "data_flow" },
  { id: "e4", sourceId: "n1", targetId: "n4", relationshipType: "data_flow" },
  { id: "e5", sourceId: "n5", targetId: "n1", relationshipType: "network" },
  { id: "e6", sourceId: "n7", targetId: "n4", relationshipType: "data_flow" },
  { id: "e7", sourceId: "n8", targetId: "n2", relationshipType: "data_flow" },
  { id: "e8", sourceId: "n9", targetId: "n4", relationshipType: "network" },
  { id: "e9", sourceId: "n1", targetId: "n10", relationshipType: "data_flow" },
  { id: "e10", sourceId: "n5", targetId: "n3", relationshipType: "network" },
];

export default function InfrastructurePage() {
  const [selectedNode, setSelectedNode] = useState<ServiceNode | null>(null);
  const [selectedEdge, setSelectedEdge] = useState<DependencyEdge | null>(null);
  const { advance } = usePhaseNavigation();
  const graphRef = useRef<any>(null);

  const handleNodeClick = (node: ServiceNode) => {
    setSelectedNode(node);
    setSelectedEdge(null);
  };

  const handleEdgeClick = (edge: DependencyEdge) => {
    setSelectedEdge(edge);
    setSelectedNode(null);
  };

  // Graph controls (these would interact with the ForceGraph2D ref in production)
  const handleZoomIn = () => {};
  const handleZoomOut = () => {};
  const handleFitView = () => {};

  return (
    <div className="mx-auto max-w-6xl space-y-6 py-4">
      <div>
        <h1 className="text-2xl font-bold text-slate-100">
          Infrastructure Map
        </h1>
        <p className="mt-1 text-slate-400">
          Dependency graph of your cloud services. Click nodes or edges to inspect.
        </p>
      </div>

      {/* Graph area */}
      <div className="relative">
        <GraphCanvas
          nodes={mockNodes}
          edges={mockEdges}
          onNodeClick={handleNodeClick}
          onEdgeClick={handleEdgeClick}
        />
        <GraphControls
          onZoomIn={handleZoomIn}
          onZoomOut={handleZoomOut}
          onFitView={handleFitView}
        />
        <NodeInspector node={selectedNode} onClose={() => setSelectedNode(null)} />
        <EdgeInspector
          edge={selectedEdge}
          nodes={mockNodes}
          onClose={() => setSelectedEdge(null)}
        />
      </div>

      {/* Legend */}
      <div className="flex flex-wrap gap-4 rounded-xl border border-slate-700 bg-slate-800/50 px-5 py-3">
        <span className="text-xs font-medium text-slate-400">Legend:</span>
        {[
          { label: "Compute", color: "bg-blue-500" },
          { label: "Database", color: "bg-purple-500" },
          { label: "Storage", color: "bg-green-500" },
          { label: "Networking", color: "bg-amber-500" },
          { label: "Serverless", color: "bg-pink-500" },
          { label: "Container", color: "bg-cyan-500" },
        ].map((item) => (
          <div key={item.label} className="flex items-center gap-1.5">
            <span className={`h-2.5 w-2.5 rounded-full ${item.color}`} />
            <span className="text-xs text-slate-400">{item.label}</span>
          </div>
        ))}
      </div>

      {/* Continue */}
      <div className="flex justify-end">
        <Button onClick={advance} size="lg" className="gap-2">
          Continue to Migration Plan <ArrowRight className="h-4 w-4" />
        </Button>
      </div>
    </div>
  );
}
