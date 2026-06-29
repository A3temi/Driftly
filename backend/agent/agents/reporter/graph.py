"""Sub-graph definition for the reporter agent.

Builds and compiles the LangGraph StateGraph that orchestrates
post-migration reporting: generate → deactivation → export.

Flow:
    generate_report → present_deactivation_checkpoints → export → END

Requirements: 6.1, 6.2, 6.3
"""

from langgraph.graph import END, START, StateGraph

from .nodes import (
    export_final_report,
    generate_migration_report,
    present_deactivation_checkpoints,
)
from .state import ReporterAgentState


def _route_after_deactivation(state: ReporterAgentState) -> str:
    """Route after deactivation checkpoints are presented.

    If there are deactivation checkpoints pending user approval,
    pause (END). Otherwise proceed to export.

    Args:
        state: The current reporter agent state.

    Returns:
        The name of the next node or END.
    """
    checkpoints = state.get("deactivation_checkpoints", [])
    # If there are checkpoints that haven't been addressed, pause
    unapproved = [cp for cp in checkpoints if not cp.get("approved", False)]
    if unapproved:
        return END  # Pause for user input
    return "export_final_report"


def build_reporter_graph() -> StateGraph:
    """Build the reporter sub-graph (uncompiled).

    Constructs the state graph with report generation, deactivation
    management, and export nodes.

    Returns:
        The configured StateGraph instance. Call .compile() to get a runnable.
    """
    graph = StateGraph(ReporterAgentState)

    # Add nodes
    graph.add_node("generate_migration_report", generate_migration_report)
    graph.add_node("present_deactivation_checkpoints", present_deactivation_checkpoints)
    graph.add_node("export_final_report", export_final_report)

    # Wire entry edge
    graph.add_edge(START, "generate_migration_report")

    # Generation → Deactivation presentation
    graph.add_edge("generate_migration_report", "present_deactivation_checkpoints")

    # Conditional: pause for deactivation approval or export
    graph.add_conditional_edges(
        "present_deactivation_checkpoints",
        _route_after_deactivation,
        {
            "export_final_report": "export_final_report",
            END: END,
        },
    )

    # Export → END
    graph.add_edge("export_final_report", END)

    return graph


# Pre-built compiled sub-graph for direct import
reporter_subgraph = build_reporter_graph().compile()
