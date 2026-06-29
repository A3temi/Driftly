"""WebSocket message protocol definitions.

Defines typed Pydantic models for all client→server and server→client
messages exchanged over the WebSocket chat connection.

Requirements: 9.1, 9.2, 9.3
"""

from typing import Any, Literal, Optional, Union

from pydantic import BaseModel


# ---------------------------------------------------------------------------
# Client → Server messages
# ---------------------------------------------------------------------------


class ChatMessage(BaseModel):
    """User sends a chat message to the agent."""

    type: Literal["chat"] = "chat"
    content: str


class CheckpointResponse(BaseModel):
    """User responds to a checkpoint decision."""

    type: Literal["checkpoint_response"] = "checkpoint_response"
    checkpoint_id: str
    action: Literal["approve", "reject"]


class ConfirmationMessage(BaseModel):
    """User responds to a generic confirmation prompt."""

    type: Literal["confirmation"] = "confirmation"
    confirmation_id: str
    value: bool


class GraphEditMessage(BaseModel):
    """User requests a graph modification (add/remove node or edge)."""

    type: Literal["graph_edit"] = "graph_edit"
    operation: Literal["add_node", "remove_node", "add_edge", "remove_edge"]
    payload: dict


# Union type for all valid client messages
ClientMessage = Union[ChatMessage, CheckpointResponse, ConfirmationMessage, GraphEditMessage]

# Discriminator mapping for parsing incoming messages
CLIENT_MESSAGE_TYPES: dict[str, type[BaseModel]] = {
    "chat": ChatMessage,
    "checkpoint_response": CheckpointResponse,
    "confirmation": ConfirmationMessage,
    "graph_edit": GraphEditMessage,
}


# ---------------------------------------------------------------------------
# Server → Client messages
# ---------------------------------------------------------------------------


class ChatResponseMessage(BaseModel):
    """Agent sends a chat response to the user."""

    type: Literal["chat_response"] = "chat_response"
    content: str
    message_id: str


class PhaseUpdateMessage(BaseModel):
    """Notifies the client of a workflow phase transition."""

    type: Literal["phase_update"] = "phase_update"
    phase: str
    data: Optional[Any] = None


class CheckpointMessage(BaseModel):
    """Agent presents a checkpoint decision to the user."""

    type: Literal["checkpoint"] = "checkpoint"
    id: str
    action: str
    resources: list[str]
    impact: str
    reversible: bool


class ErrorMessage(BaseModel):
    """Communicates an error to the client."""

    type: Literal["error"] = "error"
    code: str
    message: str
    retryable: bool


# Union type for all server messages
ServerMessage = Union[ChatResponseMessage, PhaseUpdateMessage, CheckpointMessage, ErrorMessage]
