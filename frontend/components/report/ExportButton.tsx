"use client";

import { useState } from "react";
import { Download, FileJson, FileText, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";

interface ExportButtonProps {
  onExport: (format: "json" | "pdf") => Promise<void>;
}

export function ExportButton({ onExport }: ExportButtonProps) {
  const [isExporting, setIsExporting] = useState(false);
  const [showMenu, setShowMenu] = useState(false);

  const handleExport = async (format: "json" | "pdf") => {
    setIsExporting(true);
    setShowMenu(false);
    try {
      await onExport(format);
    } finally {
      setIsExporting(false);
    }
  };

  return (
    <div className="relative">
      <Button
        variant="outline"
        onClick={() => setShowMenu(!showMenu)}
        disabled={isExporting}
        className="gap-2"
      >
        {isExporting ? (
          <Loader2 className="h-4 w-4 animate-spin" />
        ) : (
          <Download className="h-4 w-4" />
        )}
        Export Report
      </Button>

      {showMenu && (
        <div className="absolute right-0 top-full mt-2 w-44 rounded-lg border border-slate-700 bg-slate-800 shadow-xl z-10">
          <button
            type="button"
            onClick={() => handleExport("json")}
            className="flex w-full items-center gap-2 px-4 py-2.5 text-sm text-slate-200 hover:bg-slate-700/50 transition-colors rounded-t-lg"
          >
            <FileJson className="h-4 w-4 text-sky-400" />
            Export as JSON
          </button>
          <button
            type="button"
            onClick={() => handleExport("pdf")}
            className="flex w-full items-center gap-2 px-4 py-2.5 text-sm text-slate-200 hover:bg-slate-700/50 transition-colors rounded-b-lg"
          >
            <FileText className="h-4 w-4 text-emerald-400" />
            Export as PDF
          </button>
        </div>
      )}
    </div>
  );
}
