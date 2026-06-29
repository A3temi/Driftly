"""State schema for the reporter sub-graph.

Defines the ReporterAgentState TypedDict that flows through the reporter
agent's LangGraph sub-graph for post-migration reporting.

Requirements: 6.1, 6.2, 6.3
"""

from typing import Annotated, Any, Optional

from langchain_core.messages import BaseMessage
from langgraph.graph import add_messages
from typing_extensions import TypedDict


class ReporterAgentState(TypedDict):
    """State for the post-migration reporter sub-graph.

    Tracks report generation, source deactivation checkpoints, and
    export status.

    Attributes:
        messages: Conversation history with the user (uses add_messages reducer).
        session_id: Migration session identifier.
        step_results: List of completed step result dicts from execution.
        migration_plan: The migration plan that was executed.
        report: The generated post-migration report dict.
        deactivation_checkpoints: Services pending deactivation approval.
        deactivated_services: Services that have been deactivated.
        export_format: Desired export format ('json', 'markdown', 'pdf').
        export_path: Path to the exported report file.
        error: Error message if any step failed.
    """

    messages: Annotated[list[BaseMessage], add_messages]
    session_id: str
    step_results: list[dict[str, Any]]
    migration_plan: dict[str, Any]
    report: Optional[dict[str, Any]]
    deactivation_checkpoints: list[dict[str, Any]]
    deactivated_services: list[str]
    export_format: str
    export_path: Optional[str]
    error: Optional[str]
