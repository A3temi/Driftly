"""Unit tests for the WebSocket chat endpoint and connection manager.

Tests cover:
- WebSocket connection/disconnection lifecycle
- Message parsing and validation
- Protocol error handling (invalid JSON, unknown types)
- Orchestrator invocation and response delivery
- ConnectionManager methods (connect, disconnect, send, broadcast)
"""

import pytest
from fastapi.testclient import TestClient

from api.main import app
from api.websocket.handler import ConnectionManager, manager
from api.websocket.protocol import (
    CLIENT_MESSAGE_TYPES,
    ChatMessage,
    ChatResponseMessage,
    CheckpointMessage,
    CheckpointResponse,
    ConfirmationMessage,
    ErrorMessage,
    GraphEditMessage,
    PhaseUpdateMessage,
)


@pytest.fixture(autouse=True)
def clear_connections():
    """Ensure no leftover connections between tests."""
    manager.active_connections.clear()
    yield
    manager.active_connections.clear()


# ---------------------------------------------------------------------------
# Protocol model tests
# ---------------------------------------------------------------------------


class TestProtocolModels:
    """Test Pydantic message models parse correctly."""

    def test_chat_message_defaults(self):
        msg = ChatMessage(content="Hello")
        assert msg.type == "chat"
        assert msg.content == "Hello"

    def test_checkpoint_response_model(self):
        msg = CheckpointResponse(checkpoint_id="cp-1", action="approve")
        assert msg.type == "checkpoint_response"
        assert msg.checkpoint_id == "cp-1"
        assert msg.action == "approve"

    def test_confirmation_message_model(self):
        msg = ConfirmationMessage(confirmation_id="conf-1", value=True)
        assert msg.type == "confirmation"
        assert msg.value is True

    def test_graph_edit_message_model(self):
        msg = GraphEditMessage(operation="add_node", payload={"name": "redis"})
        assert msg.type == "graph_edit"
        assert msg.operation == "add_node"
        assert msg.payload == {"name": "redis"}

    def test_chat_response_message(self):
        msg = ChatResponseMessage(content="Hi there", message_id="m-1")
        assert msg.type == "chat_response"

    def test_phase_update_message(self):
        msg = PhaseUpdateMessage(phase="discovery", data={"count": 3})
        assert msg.type == "phase_update"

    def test_checkpoint_message(self):
        msg = CheckpointMessage(
            id="chk-1",
            action="delete_bucket",
            resources=["gs://my-bucket"],
            impact="Permanent data loss",
            reversible=False,
        )
        assert msg.type == "checkpoint"
        assert msg.reversible is False

    def test_error_message(self):
        msg = ErrorMessage(code="TIMEOUT", message="Request timed out", retryable=True)
        assert msg.type == "error"
        assert msg.retryable is True

    def test_client_message_types_registry(self):
        assert set(CLIENT_MESSAGE_TYPES.keys()) == {
            "chat",
            "checkpoint_response",
            "confirmation",
            "graph_edit",
        }


# ---------------------------------------------------------------------------
# ConnectionManager tests
# ---------------------------------------------------------------------------


class TestConnectionManager:
    """Test ConnectionManager logic without WebSocket transport."""

    def test_initial_state(self):
        cm = ConnectionManager()
        assert cm.active_connections == {}

    def test_disconnect_nonexistent(self):
        cm = ConnectionManager()
        # Should not raise
        cm.disconnect("nonexistent-session")

    def test_is_connected_false(self):
        cm = ConnectionManager()
        assert cm.is_connected("session-x") is False


# ---------------------------------------------------------------------------
# WebSocket endpoint integration tests
# ---------------------------------------------------------------------------


class TestWebSocketChatEndpoint:
    """Test the /api/v1/chat/{session_id} WebSocket endpoint."""

    def test_connect_and_send_chat_message(self):
        """Client can connect and send a chat message, receiving echo response."""
        client = TestClient(app)
        with client.websocket_connect("/api/v1/chat/test-session-1") as ws:
            ws.send_json({"type": "chat", "content": "Hello agent"})
            response = ws.receive_json()
            assert response["type"] == "chat_response"
            assert response["content"] == "Hello agent"
            assert "message_id" in response

    def test_connect_and_send_checkpoint_response(self):
        """Client can send a checkpoint_response and receive acknowledgement."""
        client = TestClient(app)
        with client.websocket_connect("/api/v1/chat/test-session-2") as ws:
            ws.send_json({
                "type": "checkpoint_response",
                "checkpoint_id": "cp-42",
                "action": "approve",
            })
            response = ws.receive_json()
            assert response["type"] == "chat_response"
            assert "cp-42" in response["content"]
            assert "approved" in response["content"]

    def test_connect_and_send_confirmation(self):
        """Client can send a confirmation message."""
        client = TestClient(app)
        with client.websocket_connect("/api/v1/chat/test-session-3") as ws:
            ws.send_json({
                "type": "confirmation",
                "confirmation_id": "conf-1",
                "value": False,
            })
            response = ws.receive_json()
            assert response["type"] == "chat_response"
            assert "declined" in response["content"]

    def test_connect_and_send_graph_edit(self):
        """Client can send a graph_edit message."""
        client = TestClient(app)
        with client.websocket_connect("/api/v1/chat/test-session-4") as ws:
            ws.send_json({
                "type": "graph_edit",
                "operation": "add_node",
                "payload": {"name": "redis", "category": "database"},
            })
            response = ws.receive_json()
            assert response["type"] == "chat_response"
            assert "add_node" in response["content"]

    def test_unknown_message_type_returns_error(self):
        """Unknown message type returns an error without disconnecting."""
        client = TestClient(app)
        with client.websocket_connect("/api/v1/chat/test-session-5") as ws:
            ws.send_json({"type": "invalid_type", "content": "hello"})
            response = ws.receive_json()
            assert response["type"] == "error"
            assert response["code"] == "UNKNOWN_MESSAGE_TYPE"
            assert response["retryable"] is True

            # Connection should still be alive
            ws.send_json({"type": "chat", "content": "still here"})
            response = ws.receive_json()
            assert response["type"] == "chat_response"
            assert response["content"] == "still here"

    def test_missing_type_field_returns_error(self):
        """Message without 'type' field returns an error."""
        client = TestClient(app)
        with client.websocket_connect("/api/v1/chat/test-session-6") as ws:
            ws.send_json({"content": "no type field"})
            response = ws.receive_json()
            assert response["type"] == "error"
            assert response["code"] == "UNKNOWN_MESSAGE_TYPE"

    def test_validation_error_returns_error(self):
        """Message with correct type but invalid payload returns validation error."""
        client = TestClient(app)
        with client.websocket_connect("/api/v1/chat/test-session-7") as ws:
            # checkpoint_response requires checkpoint_id and action
            ws.send_json({"type": "checkpoint_response"})
            response = ws.receive_json()
            assert response["type"] == "error"
            assert response["code"] == "VALIDATION_ERROR"
            assert response["retryable"] is True

    def test_multiple_messages_in_sequence(self):
        """Client can send multiple messages in a single session."""
        client = TestClient(app)
        with client.websocket_connect("/api/v1/chat/test-session-8") as ws:
            messages = ["First", "Second", "Third"]
            for msg in messages:
                ws.send_json({"type": "chat", "content": msg})
                response = ws.receive_json()
                assert response["content"] == msg

    def test_disconnect_cleans_up_connection(self):
        """Disconnecting removes the session from the manager."""
        client = TestClient(app)
        with client.websocket_connect("/api/v1/chat/test-session-9") as ws:
            ws.send_json({"type": "chat", "content": "hi"})
            ws.receive_json()

        # After context exits, the session should be removed
        assert not manager.is_connected("test-session-9")
