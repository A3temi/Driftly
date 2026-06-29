"""WebSocket chat endpoint for real-time agent communication.

Provides the persistent chat interface over WebSocket at /chat/{session_id}.
Messages from clients are parsed according to the protocol, routed to the
orchestrator graph, and responses are sent back over the same connection.

Requirements: 9.1, 9.2, 9.3
"""

import logging
import uuid

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from api.websocket.handler import manager
from api.websocket.protocol import (
    CLIENT_MESSAGE_TYPES,
    ChatResponseMessage,
    ErrorMessage,
    PhaseUpdateMessage,
)

logger = logging.getLogger(__name__)

router = APIRouter(tags=["chat"])


async def _invoke_orchestrator(session_id: str, message_type: str, payload: dict) -> dict:
    """Invoke the orchestrator graph with a user message.

    This is a placeholder that echoes the message back. It will be replaced
    with actual LangGraph orchestrator invocation once the agent integration
    task is completed.

    Args:
        session_id: The active session identifier.
        message_type: The type of client message received.
        payload: The parsed message content.

    Returns:
        A dictionary with the orchestrator's response data.
    """
    # Placeholder: echo chat messages, acknowledge other types
    if message_type == "chat":
        return {
            "type": "chat_response",
            "content": payload.get("content", ""),
            "phase": None,
        }
    elif message_type == "checkpoint_response":
        return {
            "type": "chat_response",
            "content": f"Checkpoint {payload.get('checkpoint_id')} {payload.get('action')}d.",
            "phase": None,
        }
    elif message_type == "confirmation":
        value = payload.get("value", False)
        return {
            "type": "chat_response",
            "content": f"Confirmation received: {'confirmed' if value else 'declined'}.",
            "phase": None,
        }
    elif message_type == "graph_edit":
        op = payload.get("operation", "unknown")
        return {
            "type": "chat_response",
            "content": f"Graph edit '{op}' acknowledged.",
            "phase": None,
        }
    else:
        return {
            "type": "chat_response",
            "content": "Message received.",
            "phase": None,
        }


@router.websocket("/chat/{session_id}")
async def websocket_chat(websocket: WebSocket, session_id: str) -> None:
    """WebSocket endpoint for persistent chat communication.

    Lifecycle:
    1. Accept connection and register with the connection manager.
    2. Enter message loop: receive JSON → parse → route to orchestrator → respond.
    3. On disconnect, clean up the connection.

    Protocol errors (malformed JSON, unknown message type) result in an error
    message sent back to the client without closing the connection.

    Args:
        websocket: The FastAPI WebSocket instance.
        session_id: Unique migration session identifier from the URL path.
    """
    await manager.connect(session_id, websocket)

    try:
        while True:
            # Receive raw JSON from client
            try:
                data = await websocket.receive_json()
            except ValueError:
                # Malformed JSON — send error and continue
                error = ErrorMessage(
                    code="INVALID_JSON",
                    message="Message must be valid JSON.",
                    retryable=True,
                )
                await manager.send_message(session_id, error.model_dump())
                continue

            # Parse the message type
            msg_type = data.get("type")
            if not msg_type or msg_type not in CLIENT_MESSAGE_TYPES:
                error = ErrorMessage(
                    code="UNKNOWN_MESSAGE_TYPE",
                    message=f"Unknown or missing message type: '{msg_type}'. "
                    f"Valid types: {list(CLIENT_MESSAGE_TYPES.keys())}",
                    retryable=True,
                )
                await manager.send_message(session_id, error.model_dump())
                continue

            # Validate the message against its Pydantic model
            model_class = CLIENT_MESSAGE_TYPES[msg_type]
            try:
                parsed_message = model_class.model_validate(data)
            except Exception as e:
                error = ErrorMessage(
                    code="VALIDATION_ERROR",
                    message=f"Invalid message payload: {e}",
                    retryable=True,
                )
                await manager.send_message(session_id, error.model_dump())
                continue

            # Route to orchestrator
            try:
                result = await _invoke_orchestrator(
                    session_id=session_id,
                    message_type=msg_type,
                    payload=parsed_message.model_dump(),
                )
            except Exception as e:
                logger.exception("Orchestrator invocation failed for session %s", session_id)
                error = ErrorMessage(
                    code="ORCHESTRATOR_ERROR",
                    message=f"Agent processing failed: {e}",
                    retryable=True,
                )
                await manager.send_message(session_id, error.model_dump())
                continue

            # Send orchestrator response back to client
            message_id = str(uuid.uuid4())
            response = ChatResponseMessage(
                content=result.get("content", ""),
                message_id=message_id,
            )
            await manager.send_message(session_id, response.model_dump())

            # If the orchestrator signaled a phase change, send a phase update
            phase = result.get("phase")
            if phase:
                phase_update = PhaseUpdateMessage(phase=phase)
                await manager.send_message(session_id, phase_update.model_dump())

    except WebSocketDisconnect:
        logger.info("Client disconnected: session=%s", session_id)
    except Exception as e:
        logger.exception("Unexpected error in WebSocket handler for session %s", session_id)
    finally:
        manager.disconnect(session_id)
