"use client";

import { useRouter } from "next/navigation";
import { usePhaseStore, PHASE_ORDER, type PhaseStatus } from "@/store/phase-store";
import { PHASES } from "@/lib/constants";
import {
  Plug,
  Search,
  DollarSign,
  Network,
  ClipboardList,
  Play,
  FileText,
  Check,
  type LucideIcon,
} from "lucide-react";

const ICON_MAP: Record<string, LucideIcon> = {
  Plug,
  Search,
  DollarSign,
  Network,
  ClipboardList,
  Play,
  FileText,
};

function StepCircle({
  status,
  icon: Icon,
}: {
  status: PhaseStatus;
  icon: LucideIcon;
}) {
  if (status === "completed") {
    return (
      <div className="flex h-9 w-9 items-center justify-center rounded-full bg-emerald-500 text-white shadow-sm">
        <Check className="h-4 w-4" />
      </div>
    );
  }

  if (status === "active") {
    return (
      <div className="relative flex h-9 w-9 items-center justify-center rounded-full border-2 border-blue-500 bg-background shadow-sm">
        <Icon className="h-4 w-4 text-blue-500" />
        <span className="absolute -top-0.5 -right-0.5 h-2.5 w-2.5 rounded-full bg-blue-500 animate-pulse" />
      </div>
    );
  }

  return (
    <div className="flex h-9 w-9 items-center justify-center rounded-full border-2 border-muted bg-muted/30 text-muted-foreground">
      <Icon className="h-4 w-4" />
    </div>
  );
}

function StepConnector({ status }: { status: "completed" | "upcoming" }) {
  return (
    <div
      className={`hidden sm:block h-0.5 flex-1 mx-1 rounded ${
        status === "completed" ? "bg-emerald-500" : "bg-muted"
      }`}
    />
  );
}

export function PhaseStepper() {
  const router = useRouter();
  const { canNavigateTo, getPhaseStatus } = usePhaseStore();

  const handleClick = (phaseId: string, route: string) => {
    if (canNavigateTo(phaseId as (typeof PHASE_ORDER)[number])) {
      router.push(route);
    }
  };

  return (
    <nav
      className="flex items-center justify-between gap-1 rounded-lg border border-border bg-card px-4 py-3 shadow-sm"
      aria-label="Migration phases"
    >
      {PHASES.map((phase, index) => {
        const status = getPhaseStatus(phase.id);
        const Icon = ICON_MAP[phase.icon] || Plug;
        const isClickable = canNavigateTo(phase.id);

        return (
          <div key={phase.id} className="contents">
            {/* Connector before (except first) */}
            {index > 0 && (
              <StepConnector
                status={
                  getPhaseStatus(PHASE_ORDER[index - 1]) === "completed"
                    ? "completed"
                    : "upcoming"
                }
              />
            )}

            {/* Step */}
            <button
              type="button"
              onClick={() => handleClick(phase.id, phase.route)}
              disabled={!isClickable}
              className={`flex flex-col items-center gap-1 transition-opacity ${
                isClickable
                  ? "cursor-pointer hover:opacity-80"
                  : "cursor-not-allowed opacity-50"
              }`}
              aria-current={status === "active" ? "step" : undefined}
              aria-label={`${phase.label} – ${status}`}
            >
              <StepCircle status={status} icon={Icon} />
              <span
                className={`text-xs font-medium ${
                  status === "active"
                    ? "text-blue-500"
                    : status === "completed"
                    ? "text-emerald-600 dark:text-emerald-400"
                    : "text-muted-foreground"
                }`}
              >
                {phase.label}
              </span>
            </button>
          </div>
        );
      })}
    </nav>
  );
}
