"""Main LangGraph state graph orchestrator for the Driftly migration workflow.

Defines the StateGraph with router, sub-agent placeholder nodes, chat handler,
and checkpoint manager. The orchestrator coordinates the overall migration
workflow by routing to specialized sub-agents based on the current phase.

Requirements: 11.1, 11.4
"""

from langgraph.graph import END, START, StateGraph

from agent.router import route_to_agent
from agent.state import OrchestratorState


# ---------------------------------------------------------------------------
# Router Node
# ---------------------------------------------------------------------------


def router_node(state: OrchestratorState) -> OrchestratorState:
    """Router node — inspects state and prepares for conditional routing.

    This node is a pass-through; the actual routing decision happens via
    the conditional edge (route_to_agent). The router node exists as the
    entry point that the conditional edge branches from.

    Args:
        state: The current orchestrator state.

    Returns:
        The state unchanged (routing is handled by the conditional edge).
    """
    return state


# ---------------------------------------------------------------------------
# Sub-Agent Placeholder Nodes
# ---------------------------------------------------------------------------
# These placeholder functions will be replaced with real LangGraph sub-graphs
# in subsequent tasks. For now they pass through the state unchanged.


def cli_agent_placeholder(state: OrchestratorState) -> OrchestratorState:
    """Placeholder for the CLI Agent sub-graph.

    Handles cloud CLI authentication and connection verification.
    Will be replaced with the real cli agent sub-graph.
    """
    return state


def discovery_agent_placeholder(state: OrchestratorState) -> OrchestratorState:
    """Placeholder for the Discovery Agent sub-graph.

    Handles project enumeration and service scanning.
    Will be replaced with the real discovery agent sub-graph.
    """
    return state


def cost_agent_placeholder(state: OrchestratorState) -> OrchestratorState:
    """Placeholder for the Cost Analyst Agent sub-graph.

    Handles billing retrieval, cost comparison, and savings calculation.
    Will be replaced with the real cost agent sub-graph.
    """
    return state


def infra_agent_placeholder(state: OrchestratorState) -> OrchestratorState:
    """Placeholder for the Infrastructure Agent sub-graph.

    Handles infrastructure knowledge graph construction and dependency detection.
    Will be replaced with the real infrastructure agent sub-graph.
    """
    return state


def planner_agent_placeholder(state: OrchestratorState) -> OrchestratorState:
    """Placeholder for the Migration Planner Agent sub-graph.

    Handles migration plan generation, validation, and modification.
    Will be replaced with the real planner agent sub-graph.
    """
    return state


def executor_agent_placeholder(state: OrchestratorState) -> OrchestratorState:
    """Placeholder for the Migration Executor Agent sub-graph.

    Handles step-by-step migration execution with rollback support.
    Will be replaced with the real executor agent sub-graph.
    """
    return state


def reporter_agent_placeholder(state: OrchestratorState) -> OrchestratorState:
    """Placeholder for the Reporter Agent sub-graph.

    Handles post-migration report generation and source deactivation.
    Will be replaced with the real reporter agent sub-graph.
    """
    return state


# ---------------------------------------------------------------------------
# Shared Service Nodes
# ---------------------------------------------------------------------------


def chat_handler_node(state: OrchestratorState) -> OrchestratorState:
    """Placeholder for the Chat Handler node.

    Handles general Q&A messages that don't map to a specific workflow phase.
    Provides context-aware responses using CKG, IKG, and session data.
    Will be replaced with a real LLM-powered chat handler.
    """
    return state


def checkpoint_manager_node(state: OrchestratorState) -> OrchestratorState:
    """Placeholder for the Checkpoint Manager node.

    Handles human-in-the-loop decision points. Pauses execution and
    presents the pending checkpoint to the user for approval or rejection.
    Will be replaced with real checkpoint logic.
    """
    return state


# ---------------------------------------------------------------------------
# State Graph Definition
# ---------------------------------------------------------------------------


def build_orchestrator_graph() -> StateGraph:
    """Build and return the orchestrator StateGraph (uncompiled).

    The graph structure:
    - START → router (entry point)
    - router → (conditional edges via route_to_agent) → sub-agent nodes
    - Each sub-agent node → END (for now; later they'll route back to router)

    Returns:
        The configured StateGraph instance (call .compile() to get a runnable).
    """
    graph = StateGraph(OrchestratorState)

    # Add the router node (entry point for conditional routing)
    graph.add_node("router", router_node)

    # Add sub-agent placeholder nodes (7 agents)
    graph.add_node("cli_agent", cli_agent_placeholder)
    graph.add_node("discovery_agent", discovery_agent_placeholder)
    graph.add_node("cost_agent", cost_agent_placeholder)
    graph.add_node("infra_agent", infra_agent_placeholder)
    graph.add_node("planner_agent", planner_agent_placeholder)
    graph.add_node("executor_agent", executor_agent_placeholder)
    graph.add_node("reporter_agent", reporter_agent_placeholder)

    # Add shared service nodes
    graph.add_node("chat_handler", chat_handler_node)
    graph.add_node("checkpoint_manager", checkpoint_manager_node)

    # Wire entry edge: START → router
    graph.add_edge(START, "router")

    # Wire conditional edges from router to all agent/service nodes
    graph.add_conditional_edges(
        "router",
        route_to_agent,
        {
            "cli_agent": "cli_agent",
            "discovery_agent": "discovery_agent",
            "cost_agent": "cost_agent",
            "infra_agent": "infra_agent",
            "planner_agent": "planner_agent",
            "executor_agent": "executor_agent",
            "reporter_agent": "reporter_agent",
            "chat_handler": "chat_handler",
            "checkpoint_manager": "checkpoint_manager",
        },
    )

    # Wire return edges: each agent node → END
    # (In later tasks, these will route back to the router for multi-step flows)
    graph.add_edge("cli_agent", END)
    graph.add_edge("discovery_agent", END)
    graph.add_edge("cost_agent", END)
    graph.add_edge("infra_agent", END)
    graph.add_edge("planner_agent", END)
    graph.add_edge("executor_agent", END)
    graph.add_edge("reporter_agent", END)
    graph.add_edge("chat_handler", END)
    graph.add_edge("checkpoint_manager", END)

    return graph


# Build the default orchestrator graph instance
orchestrator_graph = build_orchestrator_graph()

# Compile into a runnable app (can be invoked with state)
orchestrator_app = orchestrator_graph.compile()
