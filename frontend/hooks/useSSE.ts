"use client";

import { useEffect, useRef, useState, useCallback } from "react";
import { API_BASE } from "@/lib/constants";
import { useSessionStore } from "@/store/session-store";

export interface SSEMessage {
  type: string;
  data: Record<string, unknown>;
}

/**
 * Hook for Server-Sent Events streaming, used primarily for execution progress.
 */
export function useSSE(path?: string) {
  const { sessionId } = useSessionStore();
  const [lastMessage, setLastMessage] = useState<SSEMessage | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  const eventSourceRef = useRef<EventSource | null>(null);

  const connect = useCallback(
    (customPath?: string) => {
      if (!sessionId) return;

      const url = `${API_BASE}${customPath || path || `/api/v1/sessions/${sessionId}/progress`}`;

      // Close existing connection
      if (eventSourceRef.current) {
        eventSourceRef.current.close();
      }

      const es = new EventSource(url);
      eventSourceRef.current = es;

      es.onopen = () => {
        setIsConnected(true);
      };

      es.onmessage = (event) => {
        try {
          const parsed = JSON.parse(event.data) as SSEMessage;
          setLastMessage(parsed);
        } catch {
          setLastMessage({ type: "raw", data: { message: event.data } });
        }
      };

      es.onerror = () => {
        setIsConnected(false);
        es.close();
      };
    },
    [sessionId, path]
  );

  const disconnect = useCallback(() => {
    if (eventSourceRef.current) {
      eventSourceRef.current.close();
      eventSourceRef.current = null;
      setIsConnected(false);
    }
  }, []);

  useEffect(() => {
    return () => {
      disconnect();
    };
  }, [disconnect]);

  return { lastMessage, isConnected, connect, disconnect };
}
