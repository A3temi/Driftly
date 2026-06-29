"use client";

import { AlertTriangle, ShieldCheck, X } from "lucide-react";
import { wsClient } from "@/lib/ws-client";
import { useChatStore } from "@/store/chat-store";

interface CheckpointData {
  id: string;
  action: string;
  resources: string[];
  impact: string;
  reversible: boolean;
}

export function CheckpointDialog() {
  const { pendingCheckpoint, setCheckpoint } = useChatStore();

  if (!pendingCheckpoint) return null;

  const checkpoint = pendingCheckpoint as CheckpointData;

  const handleRespond = (action: "approve" | "reject") => {
    wsClient.send({
      type: "checkpoint_response",
      checkpointId: checkpoint.id,
      action,
    });
    setCheckpoint(null);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm">
      <div className="relative mx-4 w-full max-w-md rounded-lg border border-border bg-card p-6 shadow-xl">
        {/* Close button */}
        <button
          type="button"
          onClick={() => setCheckpoint(null)}
          className="absolute top-3 right-3 text-muted-foreground hover:text-foreground"
          aria-label="Dismiss checkpoint"
        >
          <X className="h-4 w-4" />
        </button>

        {/* Header */}
        <div className="mb-4 flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-full bg-amber-500/10">
            <AlertTriangle className="h-5 w-5 text-amber-500" />
          </div>
          <div>
            <h3 className="text-sm font-semibold text-foreground">
              Checkpoint Approval
            </h3>
            <p className="text-xs text-muted-foreground">
              Action requires your confirmation
            </p>
          </div>
        </div>

        {/* Action */}
        <div className="mb-3 rounded-md border border-border bg-muted/30 px-3 py-2">
          <p className="text-xs font-medium text-muted-foreground">Action</p>
          <p className="text-sm text-foreground">{checkpoint.action}</p>
        </div>

        {/* Impact */}
        <div className="mb-3 rounded-md border border-border bg-muted/30 px-3 py-2">
          <p className="text-xs font-medium text-muted-foreground">
            Estimated Impact
          </p>
          <p className="text-sm text-foreground">{checkpoint.impact}</p>
        </div>

        {/* Affected Resources */}
        {checkpoint.resources.length > 0 && (
          <div className="mb-3 rounded-md border border-border bg-muted/30 px-3 py-2">
            <p className="text-xs font-medium text-muted-foreground mb-1">
              Affected Resources
            </p>
            <ul className="space-y-0.5">
              {checkpoint.resources.map((r) => (
                <li key={r} className="text-sm text-foreground">
                  • {r}
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Reversibility Badge */}
        <div className="mb-4 flex items-center gap-1.5">
          <ShieldCheck
            className={`h-3.5 w-3.5 ${
              checkpoint.reversible ? "text-emerald-500" : "text-red-500"
            }`}
          />
          <span className="text-xs text-muted-foreground">
            {checkpoint.reversible ? "Reversible" : "Irreversible"}
          </span>
        </div>

        {/* Actions */}
        <div className="flex gap-3">
          <button
            type="button"
            onClick={() => handleRespond("reject")}
            className="flex-1 rounded-md border border-border px-4 py-2 text-sm font-medium text-foreground transition-colors hover:bg-muted"
          >
            Reject
          </button>
          <button
            type="button"
            onClick={() => handleRespond("approve")}
            className="flex-1 rounded-md bg-emerald-600 px-4 py-2 text-sm font-medium text-white transition-colors hover:bg-emerald-700"
          >
            Approve
          </button>
        </div>
      </div>
    </div>
  );
}
