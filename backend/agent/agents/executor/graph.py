"""Sub-graph definition for the migration executor agent.

Builds and compiles the LangGraph StateGraph that orchestrates step-by-step
migration execution with checkpoint, failure handling, and rollback support.

Flow:
    pick_next_step → check_checkpoint → execute_step → handle_failure/advance (loop)

Requirements: 5.1, 5.2, 5.3
"""

from langgraph.graph import END, START, StateGraph

from .nodes import advance, check_checkpoint, execute_step, handle_failure, pick_next_step
from .state import ExecutorAgentState


def _route_after_pick(state: ExecutorAgentState) -> str:
    """Route after picking the next step.

    If execution is complete, end. Otherwise check for checkpoint.

    Args:
        state: The current executor agent state.

    Returns:
        The name of the next node to execute.
    """
    if state.get("execution_complete", False):
        return END
    return "check_checkpoint"


def _route_after_checkpoint(state: ExecutorAgentState) -> str:
    """Route after checkpoint check.

    If a checkpoint is pending and not approved, pause (END).
    If approved or no checkpoint needed, proceed to execute.

    Args:
        state: The current executor agent state.

    Returns:
        The name of the next node or END.
    """
    if state.get("checkpoint_pending", False) and not state.get("checkpoint_approved", False):
        return END  # Pause for user approval
    return "execute_step"


def _route_after_execute(state: ExecutorAgentState) -> str:
    """Route after step execution.

    If the step failed, route to failure handling.
    If successful, advance to next step.

    Args:
        state: The current executor agent state.

    Returns:
        The name of the next node.
    """
    if state.get("failed_step_id"):
        return "handle_failure"
    return "advance"


def _route_after_failure(state: ExecutorAgentState) -> str:
    """Route after failure handling.

    If rollback failed, halt execution (END).
    If rollback succeeded, pause for user decision (END).
    The orchestrator will resume based on user choice.

    Args:
        state: The current executor agent state.

    Returns:
        END to pause for user input.
    """
    return END


def _route_after_advance(state: ExecutorAgentState) -> str:
    """Route after advancing to the next step.

    If execution is complete, end. Otherwise loop back to pick_next_step.

    Args:
        state: The current executor agent state.

    Returns:
        The name of the next node or END.
    """
    if state.get("execution_complete", False):
        return END
    return "pick_next_step"


def build_executor_graph() -> StateGraph:
    """Build the migration executor sub-graph (uncompiled).

    Constructs the state graph with the execution loop:
    pick → checkpoint → execute → failure/advance → loop.

    Returns:
        The configured StateGraph instance. Call .compile() to get a runnable.
    """
    graph = StateGraph(ExecutorAgentState)

    # Add nodes
    graph.add_node("pick_next_step", pick_next_step)
    graph.add_node("check_checkpoint", check_checkpoint)
    graph.add_node("execute_step", execute_step)
    graph.add_node("handle_failure", handle_failure)
    graph.add_node("advance", advance)

    # Wire entry edge
    graph.add_edge(START, "pick_next_step")

    # Pick → checkpoint or END
    graph.add_conditional_edges(
        "pick_next_step",
        _route_after_pick,
        {
            "check_checkpoint": "check_checkpoint",
            END: END,
        },
    )

    # Checkpoint → execute or END (pause)
    graph.add_conditional_edges(
        "check_checkpoint",
        _route_after_checkpoint,
        {
            "execute_step": "execute_step",
            END: END,
        },
    )

    # Execute → failure handling or advance
    graph.add_conditional_edges(
        "execute_step",
        _route_after_execute,
        {
            "handle_failure": "handle_failure",
            "advance": "advance",
        },
    )

    # Failure → END (pause for user decision)
    graph.add_conditional_edges(
        "handle_failure",
        _route_after_failure,
        {
            END: END,
        },
    )

    # Advance → loop or END
    graph.add_conditional_edges(
        "advance",
        _route_after_advance,
        {
            "pick_next_step": "pick_next_step",
            END: END,
        },
    )

    return graph


# Pre-built compiled sub-graph for direct import
executor_subgraph = build_executor_graph().compile()
