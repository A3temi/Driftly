"use client";

import { useCallback } from "react";
import { useRouter } from "next/navigation";
import { usePhaseStore, PHASE_ORDER } from "@/store/phase-store";
import { useSessionStore } from "@/store/session-store";
import { PHASE_ROUTES } from "@/lib/constants";
import type { Phase } from "@/lib/types";

/**
 * Hook for navigating between phases and advancing the workflow.
 */
export function usePhaseNavigation() {
  const router = useRouter();
  const { currentPhaseIndex, advancePhase, canNavigateTo, setPhaseIndex } =
    usePhaseStore();
  const { setCurrentPhase } = useSessionStore();

  const currentPhase = PHASE_ORDER[currentPhaseIndex];

  const navigateTo = useCallback(
    (phase: Phase) => {
      if (canNavigateTo(phase)) {
        setCurrentPhase(phase);
        router.push(PHASE_ROUTES[phase]);
      }
    },
    [canNavigateTo, setCurrentPhase, router]
  );

  const advance = useCallback(() => {
    advancePhase();
    const nextIndex = Math.min(currentPhaseIndex + 1, PHASE_ORDER.length - 1);
    const nextPhase = PHASE_ORDER[nextIndex];
    setCurrentPhase(nextPhase);
    router.push(PHASE_ROUTES[nextPhase]);
  }, [advancePhase, currentPhaseIndex, setCurrentPhase, router]);

  const goBack = useCallback(() => {
    if (currentPhaseIndex > 0) {
      const prevPhase = PHASE_ORDER[currentPhaseIndex - 1];
      setCurrentPhase(prevPhase);
      router.push(PHASE_ROUTES[prevPhase]);
    }
  }, [currentPhaseIndex, setCurrentPhase, router]);

  return {
    currentPhase,
    currentPhaseIndex,
    navigateTo,
    advance,
    goBack,
    canNavigateTo,
    isFirstPhase: currentPhaseIndex === 0,
    isLastPhase: currentPhaseIndex === PHASE_ORDER.length - 1,
  };
}
