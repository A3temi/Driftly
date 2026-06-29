"""Sub-graph definition for the migration planner agent.

Builds and compiles the LangGraph StateGraph that orchestrates migration
plan generation: generate → present → (modification cycle) → approve.

Flow:
    generate_plan → present_for_review → (handle_modifications cycle) → approve → END

Requirements: 4.1, 4.2, 4.3
"""

from langgraph.graph import END, START, StateGraph

from .nodes import approve_plan, generate_plan, handle_modifications, present_for_review
from .state import PlannerAgentState


def _route_after_review(state: PlannerAgentState) -> str:
    """Route based on user response to plan review.

    If the plan is approved, proceed to approval node.
    If there are modification requests, handle them.
    Otherwise, pause for user input (END — orchestrator will resume).

    Args:
        state: The current planner agent state.

    Returns:
        The name of the next node or END.
    """
    if state.get("plan_approved", False):
        return "approve_plan"

    modifications = state.get("modification_requests", [])
    if modifications:
        return "handle_modifications"

    # Pause for user input
    return END


def _route_after_modifications(state: PlannerAgentState) -> str:
    """Route after handling modifications.

    Always return to present_for_review to show the updated plan.

    Args:
        state: The current planner agent state.

    Returns:
        Next node name.
    """
    return "present_for_review"


def build_planner_graph() -> StateGraph:
    """Build the migration planner sub-graph (uncompiled).

    Constructs the state graph with plan generation, review presentation,
    modification handling, and approval nodes.

    Returns:
        The configured StateGraph instance. Call .compile() to get a runnable.
    """
    graph = StateGraph(PlannerAgentState)

    # Add nodes
    graph.add_node("generate_plan", generate_plan)
    graph.add_node("present_for_review", present_for_review)
    graph.add_node("handle_modifications", handle_modifications)
    graph.add_node("approve_plan", approve_plan)

    # Wire entry edge
    graph.add_edge(START, "generate_plan")

    # Generation → Presentation
    graph.add_edge("generate_plan", "present_for_review")

    # Conditional: after review, approve / modify / wait
    graph.add_conditional_edges(
        "present_for_review",
        _route_after_review,
        {
            "approve_plan": "approve_plan",
            "handle_modifications": "handle_modifications",
            END: END,
        },
    )

    # Modifications → back to review
    graph.add_conditional_edges(
        "handle_modifications",
        _route_after_modifications,
        {
            "present_for_review": "present_for_review",
        },
    )

    # Approval → END
    graph.add_edge("approve_plan", END)

    return graph


# Pre-built compiled sub-graph for direct import
planner_subgraph = build_planner_graph().compile()
