"""State schema for the migration executor sub-graph.

Defines the ExecutorAgentState TypedDict that flows through the executor
agent's LangGraph sub-graph for step-by-step migration execution.

Requirements: 5.1, 5.2, 5.3
"""

from typing import Annotated, Any, Optional

from langchain_core.messages import BaseMessage
from langgraph.graph import add_messages
from typing_extensions import TypedDict


class ExecutorAgentState(TypedDict):
    """State for the migration executor sub-graph.

    Tracks execution progress through each migration step with
    checkpoint, rollback, and failure handling support.

    Attributes:
        messages: Conversation history with the user (uses add_messages reducer).
        session_id: Migration session identifier.
        migration_plan: The approved migration plan dict.
        current_step_index: Index of the step currently being executed.
        step_results: List of completed step result dicts.
        checkpoint_pending: Whether waiting for user approval at a checkpoint.
        checkpoint_approved: Whether the pending checkpoint was approved.
        execution_complete: Whether all steps have been executed.
        failed_step_id: ID of the step that failed (if any).
        rollback_completed: Whether rollback was completed for a failure.
        error: Error message if any step failed.
    """

    messages: Annotated[list[BaseMessage], add_messages]
    session_id: str
    migration_plan: dict[str, Any]
    current_step_index: int
    step_results: list[dict[str, Any]]
    checkpoint_pending: bool
    checkpoint_approved: bool
    execution_complete: bool
    failed_step_id: Optional[str]
    rollback_completed: bool
    error: Optional[str]
