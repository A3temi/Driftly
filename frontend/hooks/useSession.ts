"use client";

import { useCallback, useState } from "react";
import { apiClient } from "@/lib/api-client";
import { useSessionStore } from "@/store/session-store";

/**
 * Hook for session creation and resumption.
 */
export function useSession() {
  const { sessionId, setSessionId, setCurrentPhase, reset } = useSessionStore();
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const createSession = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const session = await apiClient.createSession();
      setSessionId(session.id);
      setCurrentPhase(session.currentPhase);
      return session;
    } catch (err) {
      const message = err instanceof Error ? err.message : "Failed to create session";
      setError(message);
      return null;
    } finally {
      setIsLoading(false);
    }
  }, [setSessionId, setCurrentPhase]);

  const resumeSession = useCallback(
    async (id: string) => {
      setIsLoading(true);
      setError(null);
      try {
        const session = await apiClient.getSession(id);
        setSessionId(session.id);
        setCurrentPhase(session.currentPhase);
        return session;
      } catch (err) {
        const message = err instanceof Error ? err.message : "Failed to resume session";
        setError(message);
        return null;
      } finally {
        setIsLoading(false);
      }
    },
    [setSessionId, setCurrentPhase]
  );

  const clearSession = useCallback(() => {
    reset();
  }, [reset]);

  return {
    sessionId,
    isLoading,
    error,
    createSession,
    resumeSession,
    clearSession,
  };
}
