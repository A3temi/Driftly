import { create } from 'zustand';
import { Phase } from '@/lib/types';

export const PHASE_ORDER: Phase[] = [
  "onboarding",
  "discovery",
  "cost",
  "infrastructure",
  "plan",
  "execution",
  "report",
];

export type PhaseStatus = "completed" | "active" | "upcoming";

interface PhaseState {
  currentPhaseIndex: number;
  completedPhases: Phase[];

  // Actions
  advancePhase: () => void;
  markCompleted: (phase: Phase) => void;
  canNavigateTo: (phase: Phase) => boolean;
  getPhaseStatus: (phase: Phase) => PhaseStatus;
  setPhaseIndex: (index: number) => void;
  reset: () => void;
}

export const usePhaseStore = create<PhaseState>((set, get) => ({
  currentPhaseIndex: 0,
  completedPhases: [],

  advancePhase: () =>
    set((state) => {
      const nextIndex = Math.min(
        state.currentPhaseIndex + 1,
        PHASE_ORDER.length - 1
      );
      const currentPhase = PHASE_ORDER[state.currentPhaseIndex];
      const completed = state.completedPhases.includes(currentPhase)
        ? state.completedPhases
        : [...state.completedPhases, currentPhase];
      return { currentPhaseIndex: nextIndex, completedPhases: completed };
    }),

  markCompleted: (phase) =>
    set((state) => ({
      completedPhases: state.completedPhases.includes(phase)
        ? state.completedPhases
        : [...state.completedPhases, phase],
    })),

  canNavigateTo: (phase) => {
    const state = get();
    const targetIndex = PHASE_ORDER.indexOf(phase);
    // Can navigate to completed phases or the current active phase
    return targetIndex <= state.currentPhaseIndex;
  },

  getPhaseStatus: (phase) => {
    const state = get();
    const phaseIndex = PHASE_ORDER.indexOf(phase);
    if (phaseIndex < state.currentPhaseIndex) return "completed";
    if (phaseIndex === state.currentPhaseIndex) return "active";
    return "upcoming";
  },

  setPhaseIndex: (index) =>
    set({ currentPhaseIndex: Math.max(0, Math.min(index, PHASE_ORDER.length - 1)) }),

  reset: () => set({ currentPhaseIndex: 0, completedPhases: [] }),
}));
