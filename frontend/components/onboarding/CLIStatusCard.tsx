"use client";

import { motion } from "framer-motion";
import {
  CheckCircle2,
  XCircle,
  Loader2,
  Terminal,
  ShieldCheck,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import type { CLIStatus } from "@/lib/types";

interface CLIStatusCardProps {
  cliInstalled: CLIStatus;
  cliAuthenticated: CLIStatus;
  providerName: string;
  onCheckInstall: () => void;
  onCheckAuth: () => void;
  isChecking: boolean;
}

function StatusIcon({ status }: { status: CLIStatus }) {
  switch (status) {
    case "installed":
    case "authenticated":
      return <CheckCircle2 className="h-5 w-5 text-emerald-400" />;
    case "not_found":
    case "auth_failed":
    case "network_error":
      return <XCircle className="h-5 w-5 text-red-400" />;
    default:
      return <div className="h-5 w-5 rounded-full border-2 border-slate-600" />;
  }
}

function statusLabel(status: CLIStatus): string {
  switch (status) {
    case "installed":
      return "Installed";
    case "authenticated":
      return "Authenticated";
    case "not_found":
      return "Not found";
    case "auth_failed":
      return "Auth failed";
    case "network_error":
      return "Network error";
    default:
      return "Not checked";
  }
}

export function CLIStatusCard({
  cliInstalled,
  cliAuthenticated,
  providerName,
  onCheckInstall,
  onCheckAuth,
  isChecking,
}: CLIStatusCardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="rounded-xl border border-slate-700 bg-slate-800/50 p-6"
    >
      <h3 className="text-base font-semibold text-slate-100 mb-4">
        {providerName} CLI Status
      </h3>

      <div className="space-y-4">
        {/* CLI Install Check */}
        <div className="flex items-center justify-between rounded-lg border border-slate-700 bg-slate-900/50 px-4 py-3">
          <div className="flex items-center gap-3">
            <Terminal className="h-5 w-5 text-slate-400" />
            <div>
              <p className="text-sm font-medium text-slate-200">CLI Installed</p>
              <p className="text-xs text-slate-500">{statusLabel(cliInstalled)}</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <StatusIcon status={cliInstalled} />
            {cliInstalled === "not_checked" && (
              <Button
                size="sm"
                variant="outline"
                onClick={onCheckInstall}
                disabled={isChecking}
              >
                {isChecking ? (
                  <Loader2 className="h-3 w-3 animate-spin" />
                ) : (
                  "Check"
                )}
              </Button>
            )}
          </div>
        </div>

        {/* Auth Check */}
        <div className="flex items-center justify-between rounded-lg border border-slate-700 bg-slate-900/50 px-4 py-3">
          <div className="flex items-center gap-3">
            <ShieldCheck className="h-5 w-5 text-slate-400" />
            <div>
              <p className="text-sm font-medium text-slate-200">Authenticated</p>
              <p className="text-xs text-slate-500">
                {statusLabel(cliAuthenticated)}
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <StatusIcon status={cliAuthenticated} />
            {cliInstalled === "installed" &&
              cliAuthenticated === "not_checked" && (
                <Button
                  size="sm"
                  variant="outline"
                  onClick={onCheckAuth}
                  disabled={isChecking}
                >
                  {isChecking ? (
                    <Loader2 className="h-3 w-3 animate-spin" />
                  ) : (
                    "Check"
                  )}
                </Button>
              )}
          </div>
        </div>
      </div>
    </motion.div>
  );
}
