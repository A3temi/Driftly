"""State schema for the Discovery sub-graph.

Defines the DiscoveryState TypedDict that flows through the Discovery agent's
LangGraph sub-graph for project listing, service scanning, and confirmation.

Requirements: 2.1, 2.2, 2.3, 2.4
"""

from typing import Annotated, Optional

from langchain_core.messages import BaseMessage
from langgraph.graph import add_messages
from typing_extensions import TypedDict

from agent.shared.models import ServiceInfo


class DiscoveryState(TypedDict):
    """State for the Discovery sub-graph.

    Tracks project listing, selection, service scanning, and user confirmation
    throughout the discovery phase of the migration workflow.

    Attributes:
        messages: Conversation history with the user (uses add_messages reducer).
        provider: Source cloud provider identifier ('gcp' or 'aws').
        projects: List of discovered projects/accounts from the cloud provider.
        selected_project: The project ID chosen by the user for scanning.
        discovered_services: Services found in the selected project, grouped by category.
        services_confirmed: Whether the user has confirmed the discovered services.
        error: Error message if any step failed.
    """

    messages: Annotated[list[BaseMessage], add_messages]
    provider: str  # "gcp" or "aws"
    projects: list[dict]
    selected_project: Optional[str]
    discovered_services: list[ServiceInfo]
    services_confirmed: bool
    error: Optional[str]
