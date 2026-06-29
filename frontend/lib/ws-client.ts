import { WS_BASE, type ClientMessage, type ServerMessage } from "./constants";

type MessageHandler = (msg: ServerMessage) => void;
type ConnectionHandler = () => void;

/**
 * WebSocket client with auto-reconnect and typed pub/sub messaging.
 *
 * Usage:
 *   wsClient.connect("session-123");
 *   const unsub = wsClient.subscribe("chat_response", (msg) => { ... });
 *   wsClient.send({ type: "chat", content: "hello" });
 *   unsub(); // unsubscribe
 *   wsClient.disconnect();
 */
class WebSocketClient {
  private ws: WebSocket | null = null;
  private handlers: Map<string, Set<MessageHandler>> = new Map();
  private reconnectAttempts = 0;
  private maxReconnects = 5;
  private reconnectTimer: ReturnType<typeof setTimeout> | null = null;
  private sessionId: string | null = null;
  private onConnectHandlers: Set<ConnectionHandler> = new Set();
  private onDisconnectHandlers: Set<ConnectionHandler> = new Set();

  /**
   * Connect to the WebSocket server for a given session.
   */
  connect(sessionId: string): void {
    // Clean up any existing connection
    this.disconnect();

    this.sessionId = sessionId;
    this.reconnectAttempts = 0;

    const url = `${WS_BASE}/api/v1/chat/${sessionId}`;
    this.ws = new WebSocket(url);

    this.ws.onopen = () => {
      this.reconnectAttempts = 0;
      this.onConnectHandlers.forEach((handler) => handler());
    };

    this.ws.onmessage = (event: MessageEvent) => {
      try {
        const message = JSON.parse(event.data) as ServerMessage;
        this.dispatch(message);
      } catch {
        // Ignore malformed messages
        console.warn("[ws-client] Failed to parse message:", event.data);
      }
    };

    this.ws.onclose = () => {
      this.onDisconnectHandlers.forEach((handler) => handler());
      this.reconnect();
    };

    this.ws.onerror = () => {
      // onerror is always followed by onclose, so reconnect happens there
    };
  }

  /**
   * Disconnect from the WebSocket server.
   */
  disconnect(): void {
    if (this.reconnectTimer) {
      clearTimeout(this.reconnectTimer);
      this.reconnectTimer = null;
    }

    if (this.ws) {
      // Prevent reconnect on intentional close
      this.ws.onclose = null;
      this.ws.close();
      this.ws = null;
    }

    this.sessionId = null;
  }

  /**
   * Send a typed message to the server.
   */
  send(message: ClientMessage): void {
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN) {
      console.warn("[ws-client] Cannot send, WebSocket not open");
      return;
    }

    this.ws.send(JSON.stringify(message));
  }

  /**
   * Subscribe to a specific message type.
   * Returns an unsubscribe function.
   */
  subscribe(type: string, handler: MessageHandler): () => void {
    if (!this.handlers.has(type)) {
      this.handlers.set(type, new Set());
    }
    this.handlers.get(type)!.add(handler);

    // Return unsubscribe function
    return () => {
      const set = this.handlers.get(type);
      if (set) {
        set.delete(handler);
        if (set.size === 0) {
          this.handlers.delete(type);
        }
      }
    };
  }

  /**
   * Subscribe to all messages regardless of type.
   * Returns an unsubscribe function.
   */
  subscribeAll(handler: MessageHandler): () => void {
    return this.subscribe("*", handler);
  }

  /**
   * Register a handler for connection open events.
   */
  onConnect(handler: ConnectionHandler): () => void {
    this.onConnectHandlers.add(handler);
    return () => {
      this.onConnectHandlers.delete(handler);
    };
  }

  /**
   * Register a handler for connection close events.
   */
  onDisconnect(handler: ConnectionHandler): () => void {
    this.onDisconnectHandlers.add(handler);
    return () => {
      this.onDisconnectHandlers.delete(handler);
    };
  }

  /**
   * Whether the WebSocket is currently connected and open.
   */
  get isConnected(): boolean {
    return this.ws !== null && this.ws.readyState === WebSocket.OPEN;
  }

  // --- Private ---

  private dispatch(message: ServerMessage): void {
    // Dispatch to type-specific handlers
    const typeHandlers = this.handlers.get(message.type);
    if (typeHandlers) {
      typeHandlers.forEach((handler) => handler(message));
    }

    // Dispatch to wildcard handlers
    const allHandlers = this.handlers.get("*");
    if (allHandlers) {
      allHandlers.forEach((handler) => handler(message));
    }
  }

  /**
   * Auto-reconnect with exponential backoff: 1s, 2s, 4s, 8s, 16s.
   */
  private reconnect(): void {
    if (this.reconnectAttempts >= this.maxReconnects) {
      console.warn(
        "[ws-client] Max reconnect attempts reached, giving up"
      );
      return;
    }

    if (!this.sessionId) {
      return;
    }

    const delay = Math.pow(2, this.reconnectAttempts) * 1000; // 1s, 2s, 4s, 8s, 16s
    this.reconnectAttempts++;

    console.info(
      `[ws-client] Reconnecting in ${delay}ms (attempt ${this.reconnectAttempts}/${this.maxReconnects})`
    );

    this.reconnectTimer = setTimeout(() => {
      if (this.sessionId) {
        this.connect(this.sessionId);
      }
    }, delay);
  }
}

export const wsClient = new WebSocketClient();
