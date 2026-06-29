"""State schema for the migration planner sub-graph.

Defines the PlannerAgentState TypedDict that flows through the planner
agent's LangGraph sub-graph for plan generation and review.

Requirements: 4.1, 4.2, 4.3
"""

from typing import Annotated, Any, Optional

from langchain_core.messages import BaseMessage
from langgraph.graph import add_messages
from typing_extensions import TypedDict


class PlannerAgentState(TypedDict):
    """State for the migration planner sub-graph.

    Tracks the migration plan generation, user review, and modification cycle.

    Attributes:
        messages: Conversation history with the user (uses add_messages reducer).
        session_id: Migration session identifier.
        services: List of service dicts to plan migration for.
        dependency_order: Topologically sorted service IDs.
        migration_plan: The generated migration plan dict.
        plan_approved: Whether the user has approved the plan.
        modification_requests: List of user modification requests.
        review_iterations: Count of plan review iterations.
        error: Error message if any step failed.
    """

    messages: Annotated[list[BaseMessage], add_messages]
    session_id: str
    services: list[dict[str, Any]]
    dependency_order: list[str]
    migration_plan: Optional[dict[str, Any]]
    plan_approved: bool
    modification_requests: list[str]
    review_iterations: int
    error: Optional[str]
