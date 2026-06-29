"""State schema for the infrastructure knowledge graph sub-graph.

Defines the InfraAgentState TypedDict that flows through the infrastructure
agent's LangGraph sub-graph for building and querying the IKG.

Requirements: 3.1, 3.2, 3.3
"""

from typing import Annotated, Any, Optional

from langchain_core.messages import BaseMessage
from langgraph.graph import add_messages
from typing_extensions import TypedDict


class InfraAgentState(TypedDict):
    """State for the infrastructure knowledge graph sub-graph.

    Tracks services, dependencies, and disambiguation status as the
    sub-graph builds the Infrastructure Knowledge Graph.

    Attributes:
        messages: Conversation history with the user (uses add_messages reducer).
        session_id: Migration session identifier.
        provider: Source cloud provider identifier ('gcp' or 'aws').
        services: List of discovered service dicts to graph.
        graph_built: Whether the IKG has been created.
        detected_dependencies: List of detected dependency edge dicts.
        uncertain_dependencies: Dependencies that need user confirmation.
        confirmed_dependencies: Dependencies confirmed by the user.
        rejected_dependencies: Dependencies rejected by the user.
        graph_data: The final graph structure (nodes + edges).
        error: Error message if any step failed.
    """

    messages: Annotated[list[BaseMessage], add_messages]
    session_id: str
    provider: str
    services: list[dict[str, Any]]
    graph_built: bool
    detected_dependencies: list[dict[str, Any]]
    uncertain_dependencies: list[dict[str, Any]]
    confirmed_dependencies: list[dict[str, Any]]
    rejected_dependencies: list[dict[str, Any]]
    graph_data: Optional[dict[str, Any]]
    error: Optional[str]
