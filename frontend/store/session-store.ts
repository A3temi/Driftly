import { create } from 'zustand';
import { Phase, CloudProvider } from '@/lib/types';

interface SessionState {
  sessionId: string | null;
  currentPhase: Phase;
  sourceCloud: CloudProvider | null;
  projectId: string | null;
  phaseData: Record<string, any>;
  isConnected: boolean;

  // Actions
  setSessionId: (id: string) => void;
  setCurrentPhase: (phase: Phase) => void;
  setSourceCloud: (provider: CloudProvider) => void;
  setProjectId: (id: string) => void;
  setPhaseData: (phase: Phase, data: any) => void;
  setConnected: (connected: boolean) => void;
  reset: () => void;
}

const initialState = {
  sessionId: null,
  currentPhase: "onboarding" as Phase,
  sourceCloud: null,
  projectId: null,
  phaseData: {},
  isConnected: false,
};

export const useSessionStore = create<SessionState>((set) => ({
  ...initialState,

  setSessionId: (id) => set({ sessionId: id }),
  setCurrentPhase: (phase) => set({ currentPhase: phase }),
  setSourceCloud: (provider) => set({ sourceCloud: provider }),
  setProjectId: (id) => set({ projectId: id }),
  setPhaseData: (phase, data) =>
    set((state) => ({
      phaseData: { ...state.phaseData, [phase]: data },
    })),
  setConnected: (connected) => set({ isConnected: connected }),
  reset: () => set(initialState),
}));
