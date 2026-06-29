"""LangGraph state schema for the Driftly orchestrator agent.

Defines the global OrchestratorState TypedDict that flows through the
LangGraph state graph, along with helper functions for state initialization
and phase navigation.

Requirements: 11.1, 11.4
"""

from typing import Any, Optional, Annotated

from langchain_core.messages import BaseMessage
from langgraph.graph import add_messages
from typing_extensions import TypedDict

from agent.shared.models import (
    CheckpointRequest,
    CloudProvider,
    ConnectionStatus,
    CostReport,
    GraphData,
    MigrationPlan,
    Phase,
    Report,
    ServiceInfo,
    StepResult,
)

# Ordered list of phases for navigation and progression checks.
PHASE_ORDER: list[Phase] = [
    Phase.ONBOARDING,
    Phase.DISCOVERY,
    Phase.COST_ANALYSIS,
    Phase.INFRASTRUCTURE,
    Phase.PLAN_REVIEW,
    Phase.EXECUTION,
    Phase.REPORT,
]


class OrchestratorState(TypedDict):
    """Global state managed by the Driftly orchestrator.

    This TypedDict defines the complete state that flows through
    the LangGraph state graph. Each field represents a piece of
    information accumulated across workflow phases.
    """

    # Session identification
    session_id: str

    # Current workflow phase
    current_phase: Phase

    # Conversation history (uses LangGraph's add_messages reducer)
    messages: Annotated[list[BaseMessage], add_messages]

    # Currently active sub-agent (for routing)
    active_agent: Optional[str]

    # Cloud provider configuration
    source_cloud: Optional[CloudProvider]

    # CLI connection statuses
    cli_connections: dict[str, ConnectionStatus]

    # Project discovery results
    project_id: Optional[str]
    project_name: Optional[str]
    discovered_services: list[ServiceInfo]

    # Cost analysis results
    cost_report: Optional[CostReport]

    # Infrastructure graph data
    infrastructure_graph: Optional[GraphData]

    # Migration planning
    migration_plan: Optional[MigrationPlan]

    # Execution progress
    execution_progress: list[StepResult]

    # Post-migration report
    post_migration_report: Optional[Report]

    # Human-in-the-loop checkpoint
    checkpoint_pending: Optional[CheckpointRequest]

    # Accumulated results per phase (for caching completed phase data)
    phase_results: dict[str, Any]

    # Error tracking
    errors: list[dict[str, Any]]


def create_initial_state(session_id: str) -> OrchestratorState:
    """Create a blank orchestrator state for a new session.

    Args:
        session_id: Unique identifier for the migration session.

    Returns:
        A fully initialized OrchestratorState with sensible defaults.
    """
    return OrchestratorState(
        session_id=session_id,
        current_phase=Phase.ONBOARDING,
        messages=[],
        active_agent=None,
        source_cloud=None,
        cli_connections={},
        project_id=None,
        project_name=None,
        discovered_services=[],
        cost_report=None,
        infrastructure_graph=None,
        migration_plan=None,
        execution_progress=[],
        post_migration_report=None,
        checkpoint_pending=None,
        phase_results={},
        errors=[],
    )


def get_phase_index(phase: Phase) -> int:
    """Return the ordinal index of a phase in the workflow.

    Args:
        phase: The Phase enum member.

    Returns:
        Zero-based index representing the phase position.

    Raises:
        ValueError: If the phase is not found in PHASE_ORDER.
    """
    try:
        return PHASE_ORDER.index(phase)
    except ValueError:
        raise ValueError(f"Unknown phase: {phase!r}. Valid phases: {[p.value for p in PHASE_ORDER]}")


def is_phase_completed(state: OrchestratorState, phase: Phase) -> bool:
    """Check whether a given phase has been completed.

    A phase is considered completed if:
    - The current phase is beyond it in the workflow order, OR
    - The phase has cached results in phase_results.

    Args:
        state: The current orchestrator state.
        phase: The phase to check.

    Returns:
        True if the phase is completed, False otherwise.
    """
    current_idx = get_phase_index(state["current_phase"])
    check_idx = get_phase_index(phase)

    # If we're past this phase, it's completed
    if check_idx < current_idx:
        return True

    # Also check if phase has cached results
    return phase.value in state.get("phase_results", {})
