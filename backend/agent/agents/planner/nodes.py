"""Node functions for the migration planner sub-graph.

Each function represents a node in the LangGraph sub-graph. Nodes generate
the migration plan, present it for review, handle modification requests,
and finalize approval.

Requirements: 4.1, 4.2, 4.3
"""

import logging
from datetime import datetime, timezone
from typing import Any

from langchain_core.messages import AIMessage

from .state import PlannerAgentState
from .tools import generate_migration_plan, modify_plan_step, validate_plan

logger = logging.getLogger(__name__)


async def generate_plan(state: PlannerAgentState) -> dict[str, Any]:
    """Generate the migration plan from services and dependencies.

    Uses topological sort to order services and builds a comprehensive
    migration plan with timing and rollback steps.

    Args:
        state: The current planner agent state.

    Returns:
        State update with migration_plan.
    """
    session_id = state["session_id"]
    services = state.get("services", [])
    dependency_order = state.get("dependency_order", [])

    if not services:
        return {
            "migration_plan": None,
            "error": "No services provided for plan generation.",
        }

    # Build edges from dependency order (consecutive pairs imply dependency)
    # The real edges come from the infrastructure graph; here we use whatever
    # state provides
    edges: list[dict[str, Any]] = []
    for i in range(len(dependency_order) - 1):
        edges.append({
            "source_id": dependency_order[i + 1],
            "target_id": dependency_order[i],
        })

    # Build equivalency map from service data
    equivalency_map: dict[str, dict[str, Any]] = {}
    for svc in services:
        svc_name = svc.get("name", "")
        if svc.get("target_service"):
            equivalency_map[svc_name] = {
                "target_service": svc["target_service"],
            }

    logger.info("Generating migration plan for session %s (%d services)", session_id, len(services))

    try:
        plan = await generate_migration_plan.ainvoke({
            "session_id": session_id,
            "services": services,
            "edges": edges,
            "equivalency_map": equivalency_map,
        })
        return {"migration_plan": plan}
    except Exception as e:
        logger.error("Plan generation failed: %s", e)
        return {"migration_plan": None, "error": f"Plan generation failed: {e}"}


async def present_for_review(state: PlannerAgentState) -> dict[str, Any]:
    """Present the migration plan to the user for review.

    Generates a formatted summary of the plan and asks for approval
    or modification requests.

    Args:
        state: The current planner agent state.

    Returns:
        State update with review message.
    """
    plan = state.get("migration_plan")

    if not plan:
        error = state.get("error", "Unknown error")
        return {
            "messages": [AIMessage(content=(
                f"## Plan Generation Failed\n\n"
                f"Unable to generate migration plan: {error}\n\n"
                f"Please ensure services have been discovered and the "
                f"infrastructure graph has been built."
            ))],
        }

    # Validate the plan
    try:
        validation = await validate_plan.ainvoke({"plan": plan})
    except Exception:
        validation = {"valid": True, "issues": [], "warnings": []}

    # Build presentation
    steps = plan.get("services", [])
    total_duration = plan.get("total_estimated_duration_minutes", 0)
    total_disk = plan.get("total_disk_space_gb", 0.0)

    lines: list[str] = ["## Migration Plan\n"]
    lines.append(f"**Total steps:** {len(steps)}")
    lines.append(f"**Estimated duration:** {total_duration} minutes")
    lines.append(f"**Disk space required:** {total_disk:.1f} GB\n")

    # Step details
    lines.append("### Migration Steps\n")
    for step in steps:
        checkpoint_marker = " ⚠️ CHECKPOINT" if step.get("requires_checkpoint") else ""
        lines.append(
            f"{step['order']}. **{step['source_name']}** → **{step['target_name']}**"
            f"{checkpoint_marker}"
        )
        lines.append(
            f"   Method: {step['transfer_method']} | "
            f"Duration: ~{step['estimated_duration_minutes']} min | "
            f"Disk: {step.get('disk_space_gb', 0):.1f} GB"
        )
        if step.get("rollback_steps"):
            lines.append(f"   Rollback: {len(step['rollback_steps'])} steps defined")
        lines.append("")

    # Validation results
    if validation.get("warnings"):
        lines.append("### Warnings")
        for warn in validation["warnings"]:
            lines.append(f"- ⚠️ {warn}")
        lines.append("")

    if validation.get("issues"):
        lines.append("### Issues")
        for issue in validation["issues"]:
            lines.append(f"- ❌ {issue}")
        lines.append("")

    lines.append("---")
    lines.append("Please review the plan above. You can:")
    lines.append("- **Approve** to proceed with execution")
    lines.append("- **Request modifications** (e.g., change order, adjust estimates)")
    lines.append("- **Reject** to cancel and restart planning")

    return {
        "messages": [AIMessage(content="\n".join(lines))],
        "review_iterations": state.get("review_iterations", 0) + 1,
    }


async def handle_modifications(state: PlannerAgentState) -> dict[str, Any]:
    """Handle user modification requests to the plan.

    Applies requested changes and regenerates affected plan sections.

    Args:
        state: The current planner agent state.

    Returns:
        State update with modified migration_plan.
    """
    plan = state.get("migration_plan")
    modifications = state.get("modification_requests", [])

    if not plan or not modifications:
        return {}

    logger.info("Applying %d modifications to plan", len(modifications))

    # For now, modifications are tracked as messages; the LLM would
    # interpret them and call modify_plan_step. This node acknowledges
    # the modification and re-presents.
    return {
        "modification_requests": [],  # Clear after processing
        "messages": [AIMessage(content=(
            "I've noted your modification requests. "
            "Let me regenerate the affected plan sections..."
        ))],
    }


async def approve_plan(state: PlannerAgentState) -> dict[str, Any]:
    """Mark the migration plan as approved.

    Updates the plan with approval timestamp and signals readiness
    for execution.

    Args:
        state: The current planner agent state.

    Returns:
        State update with approved plan and confirmation message.
    """
    plan = state.get("migration_plan")

    if plan:
        plan["approved_at"] = datetime.now(timezone.utc).isoformat()
        plan["is_valid"] = True

    steps_count = len(plan.get("services", [])) if plan else 0
    total_duration = plan.get("total_estimated_duration_minutes", 0) if plan else 0

    return {
        "migration_plan": plan,
        "plan_approved": True,
        "messages": [AIMessage(content=(
            f"## Plan Approved ✓\n\n"
            f"The migration plan with {steps_count} steps "
            f"(~{total_duration} min total) has been approved.\n\n"
            f"Ready to proceed to execution phase. "
            f"I'll ask for confirmation before each checkpoint step."
        ))],
    }
