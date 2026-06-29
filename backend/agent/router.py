"""Conditional routing logic for the orchestrator state graph edges.

Contains the route_to_agent function used as a conditional edge in the
LangGraph StateGraph to direct workflow execution to the appropriate
sub-agent based on the current phase and state.

Requirements: 11.1, 11.4
"""

from agent.shared.models import Phase
from agent.state import OrchestratorState


# Mapping from workflow phase to the corresponding agent node name.
PHASE_AGENT_ROUTING: dict[Phase, str] = {
    Phase.ONBOARDING: "cli_agent",
    Phase.DISCOVERY: "discovery_agent",
    Phase.COST_ANALYSIS: "cost_agent",
    Phase.INFRASTRUCTURE: "infra_agent",
    Phase.PLAN_REVIEW: "planner_agent",
    Phase.EXECUTION: "executor_agent",
    Phase.REPORT: "reporter_agent",
}


def route_to_agent(state: OrchestratorState) -> str:
    """Determine which sub-agent should handle the current state.

    This function serves as the conditional edge from the router node.
    It inspects the current workflow phase and any pending checkpoints
    to decide where execution should go next.

    Routing priority:
    1. If a checkpoint is pending → checkpoint_manager
    2. If active_agent is explicitly set → that agent
    3. Otherwise → agent mapped to current_phase

    Args:
        state: The current orchestrator state.

    Returns:
        The name of the next node to execute in the state graph.
    """
    # Priority 1: Handle pending checkpoints
    if state.get("checkpoint_pending") is not None:
        return "checkpoint_manager"

    # Priority 2: If an agent is explicitly set (e.g., for chat routing)
    active = state.get("active_agent")
    if active == "chat_handler":
        return "chat_handler"

    # Priority 3: Route based on current workflow phase
    phase = state["current_phase"]
    agent = PHASE_AGENT_ROUTING.get(phase)

    if agent is None:
        # Fallback to chat handler for unknown phases
        return "chat_handler"

    return agent
