"""Node functions for the migration executor sub-graph.

Each function represents a node in the LangGraph sub-graph. Nodes execute
migration steps, handle checkpoints, manage failures, and track progress.

Requirements: 5.1, 5.2, 5.3
"""

import logging
from typing import Any

from langchain_core.messages import AIMessage

from agent.tools.host import check_disk_space
from agent.tools.migration import (
    execute_migration_step,
    rollback_step,
    verify_target_service,
)

from .state import ExecutorAgentState
from .tools import publish_step_progress

logger = logging.getLogger(__name__)


async def pick_next_step(state: ExecutorAgentState) -> dict[str, Any]:
    """Select the next migration step to execute.

    Identifies the current step based on the step index and validates
    that execution can proceed.

    Args:
        state: The current executor agent state.

    Returns:
        State update with current step information or completion flag.
    """
    plan = state.get("migration_plan", {})
    steps = plan.get("services", [])
    current_index = state.get("current_step_index", 0)

    if current_index >= len(steps):
        return {"execution_complete": True}

    step = steps[current_index]
    total_steps = len(steps)

    logger.info(
        "Picking step %d/%d: %s → %s",
        current_index + 1,
        total_steps,
        step.get("source_name", "?"),
        step.get("target_name", "?"),
    )

    # Publish progress
    progress_pct = (current_index / total_steps) * 100
    await publish_step_progress.ainvoke({
        "session_id": state["session_id"],
        "step_id": step.get("id", ""),
        "status": "pending",
        "progress_percent": progress_pct,
        "message": f"Preparing step {current_index + 1}/{total_steps}: "
                   f"{step.get('source_name', '?')} → {step.get('target_name', '?')}",
    })

    return {
        "messages": [AIMessage(content=(
            f"**Step {current_index + 1}/{total_steps}:** "
            f"{step.get('source_name', '?')} → {step.get('target_name', '?')} "
            f"via {step.get('transfer_method', '?')}"
        ))],
    }


async def check_checkpoint(state: ExecutorAgentState) -> dict[str, Any]:
    """Check if the current step requires a checkpoint (user approval).

    If the step has requires_checkpoint=True, pauses execution and
    requests user approval.

    Args:
        state: The current executor agent state.

    Returns:
        State update with checkpoint_pending flag and user prompt.
    """
    plan = state.get("migration_plan", {})
    steps = plan.get("services", [])
    current_index = state.get("current_step_index", 0)

    if current_index >= len(steps):
        return {"checkpoint_pending": False}

    step = steps[current_index]

    if not step.get("requires_checkpoint", False):
        return {"checkpoint_pending": False, "checkpoint_approved": True}

    # Check disk space before checkpoint
    disk_needed = step.get("disk_space_gb", 0.0)
    if disk_needed > 0:
        disk_info = check_disk_space.invoke({"path": "/"})
        free_gb = disk_info.get("free_gb", 0.0)

        if free_gb < disk_needed:
            return {
                "checkpoint_pending": True,
                "messages": [AIMessage(content=(
                    f"⚠️ **Checkpoint: Insufficient Disk Space**\n\n"
                    f"Step requires {disk_needed:.1f} GB but only {free_gb:.1f} GB available.\n"
                    f"Please free up disk space before approving this step."
                ))],
            }

    return {
        "checkpoint_pending": True,
        "messages": [AIMessage(content=(
            f"⚠️ **Checkpoint Required**\n\n"
            f"Step {current_index + 1} ({step.get('source_name', '?')} → "
            f"{step.get('target_name', '?')}) requires your approval.\n\n"
            f"- Transfer method: {step.get('transfer_method', '?')}\n"
            f"- Estimated duration: {step.get('estimated_duration_minutes', '?')} min\n"
            f"- Disk space needed: {step.get('disk_space_gb', 0):.1f} GB\n\n"
            f"Reply **approve** to proceed or **skip** to skip this step."
        ))],
    }


async def execute_step(state: ExecutorAgentState) -> dict[str, Any]:
    """Execute the current migration step.

    Runs the migration command and records the result.

    Args:
        state: The current executor agent state.

    Returns:
        State update with step result and progress.
    """
    plan = state.get("migration_plan", {})
    steps = plan.get("services", [])
    current_index = state.get("current_step_index", 0)

    if current_index >= len(steps):
        return {"execution_complete": True}

    step = steps[current_index]
    total_steps = len(steps)

    # Publish executing status
    progress_pct = ((current_index + 0.5) / total_steps) * 100
    await publish_step_progress.ainvoke({
        "session_id": state["session_id"],
        "step_id": step.get("id", ""),
        "status": "executing",
        "progress_percent": progress_pct,
        "message": f"Executing: {step.get('source_name', '?')} → {step.get('target_name', '?')}",
    })

    # Execute the step
    try:
        result = await execute_migration_step.ainvoke({"step": step})
    except Exception as e:
        logger.error("Step execution raised exception: %s", e)
        result = {
            "step_id": step.get("id", ""),
            "status": "failed",
            "error": str(e),
        }

    # Record result
    step_results = state.get("step_results", []).copy()
    step_results.append(result)

    if result.get("status") == "success":
        # Publish success
        progress_pct = ((current_index + 1) / total_steps) * 100
        await publish_step_progress.ainvoke({
            "session_id": state["session_id"],
            "step_id": step.get("id", ""),
            "status": "completed",
            "progress_percent": progress_pct,
            "message": f"Completed: {step.get('source_name', '?')} → {step.get('target_name', '?')}",
        })

        return {
            "step_results": step_results,
            "messages": [AIMessage(content=(
                f"✓ Step {current_index + 1}/{total_steps} completed successfully: "
                f"{step.get('source_name', '?')} → {step.get('target_name', '?')}"
            ))],
        }
    else:
        # Step failed
        error_msg = result.get("error", "Unknown error")
        return {
            "step_results": step_results,
            "failed_step_id": step.get("id", ""),
            "error": error_msg,
            "messages": [AIMessage(content=(
                f"❌ Step {current_index + 1}/{total_steps} **failed**: "
                f"{step.get('source_name', '?')} → {step.get('target_name', '?')}\n\n"
                f"Error: {error_msg}\n\n"
                f"Initiating rollback..."
            ))],
        }


async def handle_failure(state: ExecutorAgentState) -> dict[str, Any]:
    """Handle a failed migration step by executing rollback.

    Runs the rollback commands for the failed step and reports results.

    Args:
        state: The current executor agent state.

    Returns:
        State update with rollback status.
    """
    plan = state.get("migration_plan", {})
    steps = plan.get("services", [])
    current_index = state.get("current_step_index", 0)

    if current_index >= len(steps):
        return {"rollback_completed": True}

    step = steps[current_index]

    # Publish rollback status
    await publish_step_progress.ainvoke({
        "session_id": state["session_id"],
        "step_id": step.get("id", ""),
        "status": "rolling_back",
        "progress_percent": (current_index / len(steps)) * 100,
        "message": f"Rolling back: {step.get('source_name', '?')}",
    })

    # Execute rollback
    try:
        rollback_result = await rollback_step.ainvoke({"step": step})
    except Exception as e:
        logger.error("Rollback raised exception: %s", e)
        rollback_result = {"step_id": step.get("id", ""), "status": "rollback_failed", "error": str(e)}

    if rollback_result.get("status") == "rolled_back":
        return {
            "rollback_completed": True,
            "messages": [AIMessage(content=(
                f"↩️ Rollback successful for step {current_index + 1}.\n\n"
                f"You can:\n"
                f"- **retry** — Re-attempt this step\n"
                f"- **skip** — Skip this step and continue\n"
                f"- **abort** — Stop the migration"
            ))],
        }
    else:
        return {
            "rollback_completed": False,
            "messages": [AIMessage(content=(
                f"🚨 **Critical: Rollback failed** for step {current_index + 1}.\n\n"
                f"Manual intervention may be required.\n"
                f"Error: {rollback_result.get('error', 'Unknown')}\n\n"
                f"The migration has been halted. Please check the source and "
                f"target resources manually."
            ))],
        }


async def advance(state: ExecutorAgentState) -> dict[str, Any]:
    """Advance to the next migration step.

    Increments the step index and checks if execution is complete.

    Args:
        state: The current executor agent state.

    Returns:
        State update with incremented step index or completion flag.
    """
    plan = state.get("migration_plan", {})
    steps = plan.get("services", [])
    current_index = state.get("current_step_index", 0)
    next_index = current_index + 1

    if next_index >= len(steps):
        # All steps done
        total_steps = len(steps)
        successful = sum(
            1 for r in state.get("step_results", [])
            if r.get("status") == "success"
        )

        await publish_step_progress.ainvoke({
            "session_id": state["session_id"],
            "step_id": "complete",
            "status": "completed",
            "progress_percent": 100.0,
            "message": f"Migration complete: {successful}/{total_steps} steps successful",
        })

        return {
            "current_step_index": next_index,
            "execution_complete": True,
            "messages": [AIMessage(content=(
                f"## Migration Execution Complete ✓\n\n"
                f"**{successful}/{total_steps}** steps completed successfully.\n\n"
                f"Proceeding to post-migration report generation."
            ))],
        }

    return {
        "current_step_index": next_index,
        "failed_step_id": None,
        "rollback_completed": False,
        "checkpoint_pending": False,
        "checkpoint_approved": False,
    }
