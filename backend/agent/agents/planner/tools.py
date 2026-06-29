"""LangGraph @tool functions for migration plan generation and validation.

Provides tool-decorated functions for building migration plans, estimating
resources, and validating plan feasibility.

Requirements: 4.1, 4.2, 4.3
"""

import logging
import uuid
from datetime import datetime, timezone
from typing import Any

from langchain_core.tools import tool

from .ordering import topological_sort

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Transfer method estimation tables
# ---------------------------------------------------------------------------

_TRANSFER_METHODS: dict[str, str] = {
    "compute": "cli_copy",
    "storage": "cli_copy",
    "database": "db_dump_restore",
    "serverless": "api_sync",
    "container": "cli_copy",
    "networking": "api_sync",
}

_DURATION_ESTIMATES: dict[str, int] = {
    "cli_copy": 30,
    "db_dump_restore": 60,
    "api_sync": 15,
}

_DISK_SPACE_ESTIMATES: dict[str, float] = {
    "compute": 20.0,
    "storage": 50.0,
    "database": 30.0,
    "serverless": 2.0,
    "container": 15.0,
    "networking": 1.0,
}


# ---------------------------------------------------------------------------
# Tool Definitions
# ---------------------------------------------------------------------------


@tool
def generate_migration_plan(
    session_id: str,
    services: list[dict],
    edges: list[dict],
    equivalency_map: dict,
) -> dict[str, Any]:
    """Generate a complete migration plan with ordering and rollback steps.

    Builds a migration plan that respects service dependencies using
    topological sort, estimates resources, and includes rollback procedures.

    Args:
        session_id: The migration session identifier.
        services: List of service dicts with id, name, category, region.
        edges: List of dependency edge dicts with source_id, target_id.
        equivalency_map: Map of source_service_name → target equivalent info.

    Returns:
        Dict representing the complete migration plan with steps, ordering,
        and resource estimates.
    """
    logger.info("Generating migration plan for session %s", session_id)

    # Build dependency edges as tuples for topological sort
    node_ids = [svc.get("id", "") for svc in services]
    edge_tuples = [
        (e.get("source_id", ""), e.get("target_id", ""))
        for e in edges
        if e.get("source_id") and e.get("target_id")
    ]

    # Compute migration order
    try:
        migration_order = topological_sort(node_ids, edge_tuples)
    except ValueError as e:
        logger.error("Topological sort failed: %s", e)
        # Fallback to original order
        migration_order = node_ids

    # Build service lookup
    service_map = {svc.get("id", ""): svc for svc in services}

    # Generate plan steps
    steps: list[dict[str, Any]] = []
    total_duration = 0
    total_disk_space = 0.0

    for order_idx, svc_id in enumerate(migration_order):
        svc = service_map.get(svc_id, {})
        svc_name = svc.get("name", "unknown")
        category = svc.get("category", "compute")

        # Determine target service
        equiv = equivalency_map.get(svc_name, {})
        target_name = equiv.get("target_service", f"{svc_name}_alibaba")

        # Determine transfer method and estimates
        transfer_method = _TRANSFER_METHODS.get(category, "cli_copy")
        duration = _DURATION_ESTIMATES.get(transfer_method, 30)
        disk_space = _DISK_SPACE_ESTIMATES.get(category, 10.0)

        # Build rollback steps
        rollback = _generate_rollback_steps(svc_name, target_name, transfer_method)

        # Determine if checkpoint is needed (databases and large services)
        requires_checkpoint = category in ("database", "storage") or disk_space > 25.0

        step = {
            "id": f"step-{order_idx + 1}-{svc_id}",
            "order": order_idx + 1,
            "service_id": svc_id,
            "source_name": svc_name,
            "target_name": target_name,
            "source_config": {
                "region": svc.get("region", "unknown"),
                "resource_id": svc.get("resource_id", svc_id),
            },
            "target_config": {
                "region": "cn-hangzhou",
                "resource_id": f"alibaba-{svc_id}",
            },
            "transfer_method": transfer_method,
            "estimated_duration_minutes": duration,
            "disk_space_gb": disk_space,
            "rollback_steps": rollback,
            "requires_checkpoint": requires_checkpoint,
        }

        steps.append(step)
        total_duration += duration
        total_disk_space += disk_space

    plan = {
        "id": str(uuid.uuid4()),
        "session_id": session_id,
        "services": steps,
        "total_estimated_duration_minutes": total_duration,
        "total_disk_space_gb": round(total_disk_space, 2),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "approved_at": None,
        "is_valid": True,
    }

    logger.info(
        "Generated plan with %d steps, %d min total, %.1f GB disk",
        len(steps),
        total_duration,
        total_disk_space,
    )
    return plan


@tool
def validate_plan(plan: dict) -> dict[str, Any]:
    """Validate a migration plan for feasibility.

    Checks ordering consistency, resource requirements, and rollback coverage.

    Args:
        plan: The migration plan dict to validate.

    Returns:
        Dict with 'valid' (bool), 'issues' (list of issue strings),
        and 'warnings' (list of warning strings).
    """
    issues: list[str] = []
    warnings: list[str] = []

    steps = plan.get("services", [])

    if not steps:
        issues.append("Plan has no migration steps.")
        return {"valid": False, "issues": issues, "warnings": warnings}

    # Check ordering continuity
    orders = [s.get("order", 0) for s in steps]
    expected = list(range(1, len(steps) + 1))
    if sorted(orders) != expected:
        issues.append(f"Step ordering is not continuous: {sorted(orders)}")

    # Check rollback coverage
    for step in steps:
        if not step.get("rollback_steps"):
            warnings.append(
                f"Step {step.get('id', '?')} has no rollback steps defined."
            )

    # Check disk space
    total_disk = plan.get("total_disk_space_gb", 0.0)
    if total_disk > 500:
        warnings.append(
            f"Total disk requirement ({total_disk:.1f} GB) is very high. "
            f"Consider staging the migration."
        )

    # Check duration
    total_duration = plan.get("total_estimated_duration_minutes", 0)
    if total_duration > 480:  # 8 hours
        warnings.append(
            f"Total estimated duration ({total_duration} min) exceeds 8 hours. "
            f"Consider splitting into phases."
        )

    valid = len(issues) == 0
    return {"valid": valid, "issues": issues, "warnings": warnings}


@tool
def modify_plan_step(plan: dict, step_id: str, modifications: dict) -> dict[str, Any]:
    """Apply modifications to a specific plan step.

    Updates a single step in the plan with the given modifications
    and recalculates totals.

    Args:
        plan: The current migration plan dict.
        step_id: The ID of the step to modify.
        modifications: Dict of fields to update on the step.

    Returns:
        The updated plan dict, or error if step not found.
    """
    steps = plan.get("services", [])
    step_found = False

    for step in steps:
        if step.get("id") == step_id:
            step.update(modifications)
            step_found = True
            break

    if not step_found:
        return {"error": f"Step {step_id} not found in plan."}

    # Recalculate totals
    total_duration = sum(s.get("estimated_duration_minutes", 0) for s in steps)
    total_disk = sum(s.get("disk_space_gb", 0.0) for s in steps)

    plan["total_estimated_duration_minutes"] = total_duration
    plan["total_disk_space_gb"] = round(total_disk, 2)

    return plan


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _generate_rollback_steps(
    source_name: str, target_name: str, transfer_method: str
) -> list[str]:
    """Generate rollback commands for a migration step."""
    if transfer_method == "db_dump_restore":
        return [
            f"Drop target database on {target_name}",
            f"Verify source database {source_name} is intact",
            f"Remove temporary dump files",
        ]
    elif transfer_method == "cli_copy":
        return [
            f"Delete migrated resources on {target_name}",
            f"Verify source resources on {source_name} unchanged",
            f"Clean up temporary transfer files",
        ]
    elif transfer_method == "api_sync":
        return [
            f"Deregister {target_name} configuration",
            f"Verify {source_name} original configuration",
        ]
    else:
        return [f"Manual rollback required for {source_name}"]


# ---------------------------------------------------------------------------
# Tool Collection
# ---------------------------------------------------------------------------

planner_tools = [generate_migration_plan, validate_plan, modify_plan_step]
