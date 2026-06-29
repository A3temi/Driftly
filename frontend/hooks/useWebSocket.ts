"use client";

import { useEffect, useCallback, useRef } from "react";
import { wsClient } from "@/lib/ws-client";
import { useSessionStore } from "@/store/session-store";
import type { ServerMessage } from "@/lib/constants";

/**
 * Hook to manage WebSocket connection lifecycle tied to a session.
 * Automatically connects when a session ID is available and disconnects on unmount.
 */
export function useWebSocket() {
  const { sessionId, setConnected } = useSessionStore();
  const connectedRef = useRef(false);

  useEffect(() => {
    if (!sessionId) return;

    wsClient.connect(sessionId);
    connectedRef.current = true;

    const unsubConnect = wsClient.onConnect(() => {
      setConnected(true);
    });

    const unsubDisconnect = wsClient.onDisconnect(() => {
      setConnected(false);
    });

    return () => {
      unsubConnect();
      unsubDisconnect();
      wsClient.disconnect();
      setConnected(false);
      connectedRef.current = false;
    };
  }, [sessionId, setConnected]);

  const subscribe = useCallback(
    (type: string, handler: (msg: ServerMessage) => void) => {
      return wsClient.subscribe(type, handler);
    },
    []
  );

  const send = useCallback(
    (message: Parameters<typeof wsClient.send>[0]) => {
      wsClient.send(message);
    },
    []
  );

  return {
    isConnected: connectedRef.current,
    subscribe,
    send,
  };
}
