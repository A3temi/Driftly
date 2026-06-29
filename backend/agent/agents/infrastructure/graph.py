"""Sub-graph definition for the infrastructure knowledge graph agent.

Builds and compiles the LangGraph StateGraph that orchestrates IKG
construction: build_graph → detect_dependencies → disambiguate → finalize.

Flow:
    build_graph → detect_deps → disambiguate → finalize_graph → END

Requirements: 3.1, 3.2, 3.3
"""

from langgraph.graph import END, START, StateGraph

from .nodes import build_graph, detect_deps, disambiguate, finalize_graph
from .state import InfraAgentState


def _route_after_build(state: InfraAgentState) -> str:
    """Route based on graph build results.

    If the graph was not built (no services or error), skip to disambiguate
    which will present a minimal message. Otherwise proceed to detection.

    Args:
        state: The current infrastructure agent state.

    Returns:
        The name of the next node to execute.
    """
    if not state.get("graph_built", False):
        return "disambiguate"
    return "detect_deps"


def _route_after_disambiguate(state: InfraAgentState) -> str:
    """Route based on disambiguation status.

    If there are uncertain dependencies that need user input, end the graph
    execution (the orchestrator will resume after user response). If all
    dependencies are resolved, proceed to finalize.

    Args:
        state: The current infrastructure agent state.

    Returns:
        The name of the next node to execute.
    """
    uncertain = state.get("uncertain_dependencies", [])
    if uncertain:
        # Pause for user input — the orchestrator handles resumption
        return END
    return "finalize_graph"


def build_infra_graph_def() -> StateGraph:
    """Build the infrastructure agent sub-graph (uncompiled).

    Constructs the state graph with graph building, dependency detection,
    disambiguation, and finalization nodes.

    Returns:
        The configured StateGraph instance. Call .compile() to get a runnable.
    """
    graph = StateGraph(InfraAgentState)

    # Add nodes
    graph.add_node("build_graph", build_graph)
    graph.add_node("detect_deps", detect_deps)
    graph.add_node("disambiguate", disambiguate)
    graph.add_node("finalize_graph", finalize_graph)

    # Wire entry edge
    graph.add_edge(START, "build_graph")

    # Conditional: skip detection if build failed
    graph.add_conditional_edges(
        "build_graph",
        _route_after_build,
        {
            "detect_deps": "detect_deps",
            "disambiguate": "disambiguate",
        },
    )

    # Detection → Disambiguation
    graph.add_edge("detect_deps", "disambiguate")

    # Conditional: pause for user input or finalize
    graph.add_conditional_edges(
        "disambiguate",
        _route_after_disambiguate,
        {
            END: END,
            "finalize_graph": "finalize_graph",
        },
    )

    # Finalization → END
    graph.add_edge("finalize_graph", END)

    return graph


# Pre-built compiled sub-graph for direct import
infra_subgraph = build_infra_graph_def().compile()
