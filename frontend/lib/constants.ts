import type { Phase } from "./types";

/**
 * Base URLs for API and WebSocket connections.
 */
export const API_BASE =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
export const WS_BASE =
  process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000";

/**
 * Phase definitions with labels, routes, and icon names.
 */
export const PHASES = [
  { id: "onboarding", label: "Connect", route: "/onboarding", icon: "Plug" },
  { id: "discovery", label: "Discover", route: "/discovery", icon: "Search" },
  { id: "cost", label: "Cost", route: "/cost", icon: "DollarSign" },
  {
    id: "infrastructure",
    label: "Infra",
    route: "/infrastructure",
    icon: "Network",
  },
  { id: "plan", label: "Plan", route: "/plan", icon: "ClipboardList" },
  { id: "execution", label: "Execute", route: "/execution", icon: "Play" },
  { id: "report", label: "Report", route: "/report", icon: "FileText" },
] as const;

/**
 * Ordered list of phase IDs for index-based lookups.
 */
export const PHASE_ORDER: Phase[] = PHASES.map((p) => p.id);

/**
 * Map from phase ID to its route path.
 */
export const PHASE_ROUTES: Record<Phase, string> = Object.fromEntries(
  PHASES.map((p) => [p.id, p.route])
) as Record<Phase, string>;

// --- WebSocket Message Types ---

/**
 * Messages sent from the client to the server over WebSocket.
 */
export type ClientMessage =
  | { type: "chat"; content: string }
  | {
      type: "checkpoint_response";
      checkpointId: string;
      action: "approve" | "reject";
    }
  | { type: "confirmation"; confirmationId: string; value: boolean }
  | {
      type: "graph_edit";
      operation: "add_node" | "remove_node" | "add_edge" | "remove_edge";
      payload: unknown;
    };

/**
 * Messages received from the server over WebSocket.
 */
export type ServerMessage =
  | { type: "chat_response"; content: string; messageId: string }
  | { type: "chat_stream"; chunk: string; messageId: string; done: boolean }
  | { type: "phase_update"; phase: Phase; data?: unknown }
  | {
      type: "checkpoint";
      id: string;
      action: string;
      resources: string[];
      impact: string;
      reversible: boolean;
    }
  | { type: "graph_update"; operation: string; data: unknown }
  | { type: "error"; code: string; message: string; retryable: boolean }
  | {
      type: "notification";
      level: "info" | "warning" | "error";
      message: string;
    };
