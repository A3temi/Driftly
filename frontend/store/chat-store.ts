import { create } from 'zustand';

export interface ChatMessage {
  id: string;
  role: "user" | "assistant" | "system";
  content: string;
  timestamp: string;
  type?: "text" | "checkpoint" | "confirmation" | "notification";
  actions?: any[];
}

interface ChatState {
  messages: ChatMessage[];
  isProcessing: boolean;
  pendingCheckpoint: any | null;

  // Actions
  addMessage: (msg: ChatMessage) => void;
  updateMessage: (id: string, updates: Partial<ChatMessage>) => void;
  setProcessing: (v: boolean) => void;
  setCheckpoint: (cp: any | null) => void;
  clearMessages: () => void;
}

export const useChatStore = create<ChatState>((set) => ({
  messages: [],
  isProcessing: false,
  pendingCheckpoint: null,

  addMessage: (msg) =>
    set((state) => ({ messages: [...state.messages, msg] })),
  updateMessage: (id, updates) =>
    set((state) => ({
      messages: state.messages.map((m) =>
        m.id === id ? { ...m, ...updates } : m
      ),
    })),
  setProcessing: (v) => set({ isProcessing: v }),
  setCheckpoint: (cp) => set({ pendingCheckpoint: cp }),
  clearMessages: () => set({ messages: [], pendingCheckpoint: null }),
}));
