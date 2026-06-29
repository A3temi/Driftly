"use client";

import { AlertTriangle } from "lucide-react";

interface UnmappedBannerProps {
  services: string[];
}

export function UnmappedBanner({ services }: UnmappedBannerProps) {
  if (services.length === 0) return null;

  return (
    <div className="flex items-start gap-3 rounded-xl border border-amber-500/30 bg-amber-950/30 px-5 py-4">
      <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-amber-400" />
      <div>
        <p className="text-sm font-medium text-amber-200">
          {services.length} service{services.length > 1 ? "s" : ""} could not be mapped
        </p>
        <p className="mt-1 text-xs text-amber-300/70">
          These services don't have a direct equivalent on the target cloud. Manual
          migration steps will be provided.
        </p>
        <div className="mt-2 flex flex-wrap gap-1.5">
          {services.map((svc) => (
            <span
              key={svc}
              className="rounded-md bg-amber-500/15 px-2 py-0.5 text-xs font-medium text-amber-300"
            >
              {svc}
            </span>
          ))}
        </div>
      </div>
    </div>
  );
}
