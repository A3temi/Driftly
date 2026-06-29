"""Sub-graph definition for the cost analysis agent.

Builds and compiles the LangGraph StateGraph that orchestrates cost
comparison: billing retrieval → equivalency mapping → cost calculation → report.

Flow:
    get_billing → map_equivalencies → calculate_costs → present_report → END

Requirements: 2.1, 2.2, 2.3, 2.4
"""

from langgraph.graph import END, START, StateGraph

from .nodes import calculate_costs, get_billing, map_equivalencies, present_report
from .state import CostAgentState


def _route_after_billing(state: CostAgentState) -> str:
    """Route based on billing retrieval results.

    If billing data was retrieved successfully, proceed to equivalency mapping.
    If an error occurred and no data was retrieved, go directly to report
    (which will show an error state).

    Args:
        state: The current cost agent state.

    Returns:
        The name of the next node to execute.
    """
    billing_data = state.get("billing_data", [])
    if not billing_data:
        return "present_report"
    return "map_equivalencies"


def build_cost_graph() -> StateGraph:
    """Build the cost analysis sub-graph (uncompiled).

    Constructs the state graph with billing retrieval, equivalency mapping,
    cost calculation, and report presentation nodes.

    Returns:
        The configured StateGraph instance. Call .compile() to get a runnable.
    """
    graph = StateGraph(CostAgentState)

    # Add nodes
    graph.add_node("get_billing", get_billing)
    graph.add_node("map_equivalencies", map_equivalencies)
    graph.add_node("calculate_costs", calculate_costs)
    graph.add_node("present_report", present_report)

    # Wire entry edge
    graph.add_edge(START, "get_billing")

    # Conditional edge: skip mapping if no billing data
    graph.add_conditional_edges(
        "get_billing",
        _route_after_billing,
        {
            "map_equivalencies": "map_equivalencies",
            "present_report": "present_report",
        },
    )

    # Linear flow after mapping
    graph.add_edge("map_equivalencies", "calculate_costs")
    graph.add_edge("calculate_costs", "present_report")
    graph.add_edge("present_report", END)

    return graph


# Pre-built compiled sub-graph for direct import
cost_subgraph = build_cost_graph().compile()
