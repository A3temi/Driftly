"""WebSocket connection manager.

Manages active WebSocket connections keyed by session_id. Provides
connect, disconnect, send, and broadcast operations for the chat layer.

Requirements: 9.1, 9.2, 9.3
"""

import logging

from fastapi import WebSocket

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Tracks active WebSocket connections and provides messaging utilities."""

    def __init__(self) -> None:
        # session_id → WebSocket mapping
        self.active_connections: dict[str, WebSocket] = {}

    async def connect(self, session_id: str, websocket: WebSocket) -> None:
        """Accept a WebSocket connection and register it.

        If there's already a connection for the same session_id, the old one
        is replaced (assumed stale/disconnected).

        Args:
            session_id: Unique migration session identifier.
            websocket: The FastAPI WebSocket instance.
        """
        await websocket.accept()
        # Replace any existing connection for the same session
        if session_id in self.active_connections:
            logger.info("Replacing existing connection for session %s", session_id)
        self.active_connections[session_id] = websocket
        logger.info("WebSocket connected: session=%s (total=%d)", session_id, len(self.active_connections))

    def disconnect(self, session_id: str) -> None:
        """Remove a connection from the active set.

        Args:
            session_id: The session whose connection should be removed.
        """
        self.active_connections.pop(session_id, None)
        logger.info("WebSocket disconnected: session=%s (total=%d)", session_id, len(self.active_connections))

    async def send_message(self, session_id: str, message: dict) -> None:
        """Send a JSON message to a specific session.

        If the session has no active connection, the message is silently dropped.

        Args:
            session_id: Target session identifier.
            message: Dictionary payload to send as JSON.
        """
        ws = self.active_connections.get(session_id)
        if ws:
            await ws.send_json(message)

    async def broadcast(self, message: dict) -> None:
        """Send a JSON message to all active connections.

        Args:
            message: Dictionary payload to broadcast.
        """
        for session_id, ws in list(self.active_connections.items()):
            try:
                await ws.send_json(message)
            except Exception:
                logger.warning("Failed to broadcast to session %s, removing", session_id)
                self.active_connections.pop(session_id, None)

    def is_connected(self, session_id: str) -> bool:
        """Check whether a session has an active WebSocket connection.

        Args:
            session_id: The session to check.

        Returns:
            True if the session has an active connection.
        """
        return session_id in self.active_connections


# Singleton connection manager instance shared across the application
manager = ConnectionManager()
