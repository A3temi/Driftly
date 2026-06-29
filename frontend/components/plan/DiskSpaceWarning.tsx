"use client";

import { HardDrive } from "lucide-react";

interface DiskSpaceWarningProps {
  totalGb: number;
}

export function DiskSpaceWarning({ totalGb }: DiskSpaceWarningProps) {
  if (totalGb <= 0) return null;

  return (
    <div className="flex items-center gap-3 rounded-xl border border-sky-500/30 bg-sky-950/30 px-5 py-4">
      <HardDrive className="h-5 w-5 shrink-0 text-sky-400" />
      <div>
        <p className="text-sm font-medium text-sky-200">
          {totalGb} GB of temporary disk space required
        </p>
        <p className="text-xs text-sky-300/70 mt-0.5">
          Ensure sufficient storage for data transfer operations. Space will be
          freed after verification.
        </p>
      </div>
    </div>
  );
}
