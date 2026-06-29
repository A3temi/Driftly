"use client";

import { useRef, useCallback, useEffect, useState } from "react";
import dynamic from "next/dynamic";
import type { ServiceNode, DependencyEdge } from "@/lib/types";

// Dynamic import to avoid SSR issues with canvas
const ForceGraph2D = dynamic(() => import("react-force-graph-2d"), {
  ssr: false,
});

interface GraphCanvasProps {
  nodes: ServiceNode[];
  edges: DependencyEdge[];
  onNodeClick?: (node: ServiceNode) => void;
  onEdgeClick?: (edge: DependencyEdge) => void;
}

const categoryColors: Record<string, string> = {
  compute: "#3b82f6",
  storage: "#22c55e",
  database: "#a855f7",
  networking: "#f59e0b",
  serverless: "#ec4899",
  container: "#06b6d4",
};

export function GraphCanvas({
  nodes,
  edges,
  onNodeClick,
  onEdgeClick,
}: GraphCanvasProps) {
  const graphRef = useRef<any>(null);
  const [dimensions, setDimensions] = useState({ width: 800, height: 500 });
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const updateDimensions = () => {
      if (containerRef.current) {
        setDimensions({
          width: containerRef.current.clientWidth,
          height: containerRef.current.clientHeight,
        });
      }
    };

    updateDimensions();
    window.addEventListener("resize", updateDimensions);
    return () => window.removeEventListener("resize", updateDimensions);
  }, []);

  // Convert data to force-graph format
  const graphData = {
    nodes: nodes.map((n) => ({
      id: n.id,
      name: n.name,
      category: n.category,
      serviceType: n.serviceType,
      region: n.region,
      val: 4,
      ...n,
    })),
    links: edges.map((e) => ({
      source: e.sourceId,
      target: e.targetId,
      id: e.id,
      relationshipType: e.relationshipType,
      ...e,
    })),
  };

  const handleNodeClick = useCallback(
    (node: any) => {
      if (onNodeClick) {
        onNodeClick(node as ServiceNode);
      }
      // Zoom to node
      if (graphRef.current) {
        graphRef.current.centerAt(node.x, node.y, 500);
        graphRef.current.zoom(3, 500);
      }
    },
    [onNodeClick]
  );

  const handleLinkClick = useCallback(
    (link: any) => {
      if (onEdgeClick) {
        onEdgeClick(link as DependencyEdge);
      }
    },
    [onEdgeClick]
  );

  const nodeCanvasObject = useCallback(
    (node: any, ctx: CanvasRenderingContext2D, globalScale: number) => {
      const label = node.name || "";
      const fontSize = 11 / globalScale;
      ctx.font = `${fontSize}px Inter, sans-serif`;

      const color = categoryColors[node.category] || "#64748b";

      // Node circle
      ctx.beginPath();
      ctx.arc(node.x, node.y, 6, 0, 2 * Math.PI);
      ctx.fillStyle = color;
      ctx.fill();

      // Node border
      ctx.strokeStyle = "#1e293b";
      ctx.lineWidth = 1.5 / globalScale;
      ctx.stroke();

      // Label
      ctx.fillStyle = "#e2e8f0";
      ctx.textAlign = "center";
      ctx.textBaseline = "top";
      ctx.fillText(label, node.x, node.y + 8);
    },
    []
  );

  return (
    <div
      ref={containerRef}
      className="h-[500px] w-full rounded-xl border border-slate-700 bg-slate-900/80 overflow-hidden"
    >
      <ForceGraph2D
        ref={graphRef}
        graphData={graphData}
        width={dimensions.width}
        height={dimensions.height}
        backgroundColor="#0f172a"
        nodeCanvasObject={nodeCanvasObject}
        linkColor={() => "#475569"}
        linkWidth={1.5}
        linkDirectionalArrowLength={4}
        linkDirectionalArrowRelPos={0.9}
        onNodeClick={handleNodeClick}
        onLinkClick={handleLinkClick}
        cooldownTicks={50}
        d3AlphaDecay={0.02}
        d3VelocityDecay={0.3}
      />
    </div>
  );
}
