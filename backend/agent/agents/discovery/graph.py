"""Sub-graph definition for the Discovery agent.

Builds and compiles the LangGraph StateGraph that orchestrates project
listing, user selection, service scanning, and confirmation of discovered
cloud resources.

Flow:
    discover_projects → await_selection → scan_project_services →
    present_services → handle_confirmation →
        (if confirmed → END)
        (if missing → handle_missing → present_services → handle_confirmation → ...)

Requirements: 2.1, 2.2, 2.3, 2.4
"""

from langgraph.graph import END, START, StateGraph
from langgraph.graph.state import CompiledStateGraph

from .nodes import (
    await_selection,
    discover_projects,
    handle_confirmation,
    handle_missing,
    present_services,
    scan_project_services,
)
from .state import DiscoveryState


def _route_after_project_list(state: DiscoveryState) -> str:
    """Route based on whether projects were successfully listed.

    If no projects are available (error or empty list), end the graph.
    Otherwise proceed to await user selection.

    Args:
        state: The current discovery state.

    Returns:
        The name of the next node to execute.
    """
    projects = state.get("projects", [])
    if not projects:
        return END
    return "await_selection"


def _route_after_selection(state: DiscoveryState) -> str:
    """Route based on whether a valid project was selected.

    If no project was selected (invalid input), loop back to await_selection
    for the user to try again. Otherwise proceed to scanning.

    Args:
        state: The current discovery state.

    Returns:
        The name of the next node to execute.
    """
    selected = state.get("selected_project")
    if not selected:
        return "await_selection"
    return "scan_project_services"


def _route_after_confirmation(state: DiscoveryState) -> str:
    """Route based on user confirmation of discovered services.

    If the user confirmed, end the graph. If they flagged something
    missing, route to the handle_missing clarification node.

    Args:
        state: The current discovery state.

    Returns:
        The name of the next node to execute.
    """
    confirmed = state.get("services_confirmed", False)
    if confirmed:
        return END
    return "handle_missing"


def build_discovery_graph() -> StateGraph:
    """Build the Discovery agent sub-graph (uncompiled).

    Constructs the full state graph with project listing, selection,
    service scanning, presentation, and confirmation/clarification nodes
    connected via conditional edges.

    Returns:
        The configured StateGraph instance. Call .compile() to get a runnable.
    """
    graph = StateGraph(DiscoveryState)

    # Add all nodes
    graph.add_node("discover_projects", discover_projects)
    graph.add_node("await_selection", await_selection)
    graph.add_node("scan_project_services", scan_project_services)
    graph.add_node("present_services", present_services)
    graph.add_node("handle_confirmation", handle_confirmation)
    graph.add_node("handle_missing", handle_missing)

    # Entry edge
    graph.add_edge(START, "discover_projects")

    # After listing projects: either end (no projects) or await selection
    graph.add_conditional_edges(
        "discover_projects",
        _route_after_project_list,
        {
            END: END,
            "await_selection": "await_selection",
        },
    )

    # After selection: retry selection or proceed to scanning
    graph.add_conditional_edges(
        "await_selection",
        _route_after_selection,
        {
            "await_selection": "await_selection",
            "scan_project_services": "scan_project_services",
        },
    )

    # After scanning → present services
    graph.add_edge("scan_project_services", "present_services")

    # After presenting → await confirmation
    graph.add_edge("present_services", "handle_confirmation")

    # After confirmation: end or handle missing
    graph.add_conditional_edges(
        "handle_confirmation",
        _route_after_confirmation,
        {
            END: END,
            "handle_missing": "handle_missing",
        },
    )

    # After handling missing → re-present services (loops back)
    graph.add_edge("handle_missing", "present_services")

    return graph


# Pre-built compiled sub-graph for direct import
discovery_subgraph: CompiledStateGraph = build_discovery_graph().compile()
