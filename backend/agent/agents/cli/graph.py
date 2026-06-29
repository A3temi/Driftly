"""Sub-graph definition for the CLI authentication agent.

Builds and compiles the LangGraph StateGraph that orchestrates CLI
installation checks and authentication verification for both source
and target cloud providers.

Flow:
    check_installed → (if not found → report_missing → END)
                    → verify_auth → (if failed → report_auth_failure → END)
                                   → store_success → END

Requirements: 1.1, 1.2, 1.3, 1.4, 1.5
"""

from langgraph.graph import END, START, StateGraph

from .nodes import (
    check_installed,
    report_auth_failure,
    report_missing,
    store_success,
    verify_auth,
)
from .state import CLIAgentState


def _route_after_install_check(state: CLIAgentState) -> str:
    """Route based on CLI installation status.

    If either the source or target CLI is not installed, route to the
    report_missing node. Otherwise proceed to verify_auth.

    Args:
        state: The current CLI agent state.

    Returns:
        The name of the next node to execute.
    """
    source_ok = state.get("source_cli_installed", False)
    target_ok = state.get("target_cli_installed", False)

    if not source_ok or not target_ok:
        return "report_missing"
    return "verify_auth"


def _route_after_auth_check(state: CLIAgentState) -> str:
    """Route based on authentication verification results.

    If either the source or target authentication failed, route to
    report_auth_failure. Otherwise proceed to store_success.

    Args:
        state: The current CLI agent state.

    Returns:
        The name of the next node to execute.
    """
    source_ok = state.get("source_cli_authenticated", False)
    target_ok = state.get("target_cli_authenticated", False)

    if not source_ok or not target_ok:
        return "report_auth_failure"
    return "store_success"


def build_cli_graph() -> StateGraph:
    """Build the CLI agent sub-graph (uncompiled).

    Constructs the full state graph with installation check, auth verification,
    and appropriate error reporting nodes connected via conditional edges.

    Returns:
        The configured StateGraph instance. Call .compile() to get a runnable.
    """
    graph = StateGraph(CLIAgentState)

    # Add nodes
    graph.add_node("check_installed", check_installed)
    graph.add_node("report_missing", report_missing)
    graph.add_node("verify_auth", verify_auth)
    graph.add_node("report_auth_failure", report_auth_failure)
    graph.add_node("store_success", store_success)

    # Wire entry edge
    graph.add_edge(START, "check_installed")

    # Conditional edge after installation check
    graph.add_conditional_edges(
        "check_installed",
        _route_after_install_check,
        {
            "report_missing": "report_missing",
            "verify_auth": "verify_auth",
        },
    )

    # report_missing is a terminal node
    graph.add_edge("report_missing", END)

    # Conditional edge after auth verification
    graph.add_conditional_edges(
        "verify_auth",
        _route_after_auth_check,
        {
            "report_auth_failure": "report_auth_failure",
            "store_success": "store_success",
        },
    )

    # Terminal nodes
    graph.add_edge("report_auth_failure", END)
    graph.add_edge("store_success", END)

    return graph


# Pre-built compiled sub-graph for direct import
cli_subgraph = build_cli_graph().compile()
