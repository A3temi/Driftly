"use client";

import { ZoomIn, ZoomOut, Maximize2, Filter } from "lucide-react";
import { Button } from "@/components/ui/button";

interface GraphControlsProps {
  onZoomIn: () => void;
  onZoomOut: () => void;
  onFitView: () => void;
  onFilterToggle?: () => void;
}

export function GraphControls({
  onZoomIn,
  onZoomOut,
  onFitView,
  onFilterToggle,
}: GraphControlsProps) {
  return (
    <div className="absolute left-4 top-4 flex flex-col gap-1 rounded-lg border border-slate-700 bg-slate-800/90 p-1 backdrop-blur-sm">
      <Button
        variant="ghost"
        size="icon"
        onClick={onZoomIn}
        className="h-8 w-8"
        title="Zoom In"
      >
        <ZoomIn className="h-4 w-4" />
      </Button>
      <Button
        variant="ghost"
        size="icon"
        onClick={onZoomOut}
        className="h-8 w-8"
        title="Zoom Out"
      >
        <ZoomOut className="h-4 w-4" />
      </Button>
      <Button
        variant="ghost"
        size="icon"
        onClick={onFitView}
        className="h-8 w-8"
        title="Fit to View"
      >
        <Maximize2 className="h-4 w-4" />
      </Button>
      {onFilterToggle && (
        <Button
          variant="ghost"
          size="icon"
          onClick={onFilterToggle}
          className="h-8 w-8"
          title="Filter"
        >
          <Filter className="h-4 w-4" />
        </Button>
      )}
    </div>
  );
}
