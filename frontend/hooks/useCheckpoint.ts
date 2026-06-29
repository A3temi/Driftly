"use client";

import { useCallback } from "react";
import { useChatStore } from "@/store/chat-store";
import { wsClient } from "@/lib/ws-client";

/**
 * Hook for handling checkpoint approval/rejection flows.
 */
export function useCheckpoint() {
  const { pendingCheckpoint, setCheckpoint } = useChatStore();

  const approve = useCallback(
    (checkpointId: string) => {
      wsClient.send({
        type: "checkpoint_response",
        checkpointId,
        action: "approve",
      });
      setCheckpoint(null);
    },
    [setCheckpoint]
  );

  const reject = useCallback(
    (checkpointId: string) => {
      wsClient.send({
        type: "checkpoint_response",
        checkpointId,
        action: "reject",
      });
      setCheckpoint(null);
    },
    [setCheckpoint]
  );

  return {
    pendingCheckpoint,
    approve,
    reject,
    hasPending: pendingCheckpoint !== null,
  };
}
