"""LangGraph @tool functions for post-migration reporting.

Provides tool-decorated functions for generating reports, managing
source service deactivation, and exporting results.

Requirements: 6.1, 6.2, 6.3
"""

import json
import logging
from datetime import datetime, timezone
from typing import Any

from langchain_core.tools import tool

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Injectable deactivation function (replace with mocks in tests)
# ---------------------------------------------------------------------------

_deactivation_fn: Any = None


def set_deactivation_fn(fn: Any) -> None:
    """Inject a deactivation function for source services.

    Args:
        fn: An async callable that takes (service_name, provider) and returns
            a dict with 'success' (bool) and 'message' (str).
    """
    global _deactivation_fn
    _deactivation_fn = fn


# ---------------------------------------------------------------------------
# Tool Definitions
# ---------------------------------------------------------------------------


@tool
def generate_report(
    session_id: str,
    step_results: list[dict],
    migration_plan: dict,
) -> dict[str, Any]:
    """Generate a post-migration report from execution results.

    Compiles step results into a structured report with per-service
    status, duration tracking, and summary statistics.

    Args:
        session_id: The migration session identifier.
        step_results: List of step result dicts from execution.
        migration_plan: The migration plan that was executed.

    Returns:
        Dict representing the complete post-migration report.
    """
    logger.info("Generating post-migration report for session %s", session_id)

    plan_steps = migration_plan.get("services", [])
    step_map = {r.get("step_id", ""): r for r in step_results}

    services: list[dict[str, Any]] = []
    migrated = 0
    skipped = 0
    failed = 0

    for plan_step in plan_steps:
        step_id = plan_step.get("id", "")
        result = step_map.get(step_id, {})
        status = result.get("status", "skipped")

        service_report: dict[str, Any] = {
            "service_id": plan_step.get("service_id", ""),
            "source_name": plan_step.get("source_name", ""),
            "target_name": plan_step.get("target_name", ""),
            "status": status,
            "deactivation_status": "pending" if status == "success" else "deferred",
        }

        if status == "success":
            migrated += 1
            service_report["target_resource_id"] = (
                plan_step.get("target_config", {}).get("resource_id", "")
            )
        elif status == "failed":
            failed += 1
            service_report["failure_reason"] = result.get("error", "Unknown error")
        else:
            skipped += 1
            service_report["skip_reason"] = "Not executed"

        services.append(service_report)

    # Calculate total duration
    total_duration = 0
    for result in step_results:
        total_duration += int(result.get("duration_seconds", 0) / 60)

    report = {
        "session_id": session_id,
        "services": services,
        "total_duration_minutes": max(total_duration, 1),
        "completed_at": datetime.now(timezone.utc).isoformat(),
        "migrated_count": migrated,
        "skipped_count": skipped,
        "failed_count": failed,
        "total_count": len(services),
    }

    logger.info(
        "Report generated: %d migrated, %d skipped, %d failed",
        migrated,
        skipped,
        failed,
    )
    return report


@tool
async def deactivate_source_service(
    service_name: str, provider: str
) -> dict[str, Any]:
    """Deactivate a source service after successful migration.

    Disables or stops the source service on the original cloud provider.
    Requires that the service was successfully migrated and verified.

    Args:
        service_name: Name of the source service to deactivate.
        provider: Source cloud provider ('gcp' or 'aws').

    Returns:
        Dict with 'service_name', 'status' ('deactivated' or 'failed'),
        and 'message'.
    """
    logger.info("Deactivating source service %s on %s", service_name, provider)

    if _deactivation_fn is not None:
        try:
            result = await _deactivation_fn(service_name, provider)
            return {
                "service_name": service_name,
                "provider": provider,
                "status": "deactivated" if result.get("success") else "failed",
                "message": result.get("message", ""),
            }
        except Exception as e:
            logger.error("Deactivation failed for %s: %s", service_name, e)
            return {
                "service_name": service_name,
                "provider": provider,
                "status": "failed",
                "message": str(e),
            }

    # Simulated deactivation
    return {
        "service_name": service_name,
        "provider": provider,
        "status": "deactivated",
        "message": f"[simulated] Source service {service_name} deactivated on {provider}.",
    }


@tool
def export_report(
    report: dict, format: str = "markdown", output_dir: str = "./reports"
) -> dict[str, Any]:
    """Export the migration report in the specified format.

    Generates a file with the report contents in JSON or Markdown format.

    Args:
        report: The report dict to export.
        format: Export format ('json' or 'markdown'). Default 'markdown'.
        output_dir: Directory to write the export file. Default './reports'.

    Returns:
        Dict with 'format', 'path', and 'success' flag.
    """
    session_id = report.get("session_id", "unknown")
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    filename_base = f"migration_report_{session_id}_{timestamp}"

    if format == "json":
        filename = f"{filename_base}.json"
        content = json.dumps(report, indent=2, default=str)
    else:
        filename = f"{filename_base}.md"
        content = _render_markdown_report(report)

    filepath = f"{output_dir}/{filename}"

    try:
        import os
        os.makedirs(output_dir, exist_ok=True)
        with open(filepath, "w") as f:
            f.write(content)

        logger.info("Report exported to %s", filepath)
        return {"format": format, "path": filepath, "success": True}

    except Exception as e:
        logger.error("Failed to export report: %s", e)
        return {"format": format, "path": filepath, "success": False, "error": str(e)}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _render_markdown_report(report: dict) -> str:
    """Render a migration report as Markdown."""
    lines: list[str] = []
    lines.append("# Post-Migration Report\n")
    lines.append(f"**Session:** {report.get('session_id', 'N/A')}")
    lines.append(f"**Completed:** {report.get('completed_at', 'N/A')}")
    lines.append(f"**Duration:** {report.get('total_duration_minutes', 0)} minutes\n")

    # Summary
    lines.append("## Summary\n")
    lines.append(f"| Metric | Count |")
    lines.append(f"|--------|-------|")
    lines.append(f"| Migrated | {report.get('migrated_count', 0)} |")
    lines.append(f"| Skipped | {report.get('skipped_count', 0)} |")
    lines.append(f"| Failed | {report.get('failed_count', 0)} |")
    lines.append(f"| **Total** | **{report.get('total_count', 0)}** |\n")

    # Per-service details
    services = report.get("services", [])
    if services:
        lines.append("## Service Details\n")
        lines.append("| Source | Target | Status | Deactivation |")
        lines.append("|--------|--------|--------|--------------|")
        for svc in services:
            status_icon = {"success": "✓", "failed": "✗", "skipped": "⊘"}.get(
                svc.get("status", ""), "?"
            )
            lines.append(
                f"| {svc.get('source_name', '?')} "
                f"| {svc.get('target_name', '?')} "
                f"| {status_icon} {svc.get('status', '?')} "
                f"| {svc.get('deactivation_status', '?')} |"
            )

    lines.append("\n---\n*Generated by Driftly Migration Assistant*")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Tool Collection
# ---------------------------------------------------------------------------

reporter_tools = [generate_report, deactivate_source_service, export_report]
