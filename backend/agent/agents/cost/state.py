"""State schema for the cost analysis sub-graph.

Defines the CostAgentState TypedDict that flows through the cost agent's
LangGraph sub-graph for billing retrieval, equivalency mapping, cost
calculation, and report generation.

Requirements: 2.1, 2.2, 2.3, 2.4
"""

from typing import Annotated, Any, Optional

from langchain_core.messages import BaseMessage
from langgraph.graph import add_messages
from typing_extensions import TypedDict


class CostAgentState(TypedDict):
    """State for the cost analysis and comparison sub-graph.

    Tracks billing data, equivalency mappings, cost calculations, and
    the final cost report as the sub-graph progresses through its stages.

    Attributes:
        messages: Conversation history with the user (uses add_messages reducer).
        provider: Source cloud provider identifier ('gcp' or 'aws').
        project_id: The cloud project or account identifier.
        billing_data: Raw billing line items from the source provider.
        equivalency_map: Mapping of source service → Alibaba equivalent info.
        cost_comparisons: Per-service cost comparison results.
        unmapped_services: Services with no Alibaba equivalent found.
        cost_report: The final assembled cost report dict.
        error: Error message if any step failed.
    """

    messages: Annotated[list[BaseMessage], add_messages]
    provider: str
    project_id: str
    billing_data: list[dict[str, Any]]
    equivalency_map: dict[str, dict[str, Any]]
    cost_comparisons: list[dict[str, Any]]
    unmapped_services: list[str]
    cost_report: Optional[dict[str, Any]]
    error: Optional[str]
