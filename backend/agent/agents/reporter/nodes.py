"""Node functions for the reporter sub-graph.

Each function represents a node in the LangGraph sub-graph. Nodes generate
the post-migration report, present deactivation options, and export results.

Requirements: 6.1, 6.2, 6.3
"""

import logging
from typing import Any

from langchain_core.messages import AIMessage

from .state import ReporterAgentState
from .tools import deactivate_source_service, export_report, generate_report

logger = logging.getLogger(__name__)


async def generate_migration_report(state: ReporterAgentState) -> dict[str, Any]:
    """Generate the post-migration report from execution results.

    Compiles all step results into a structured report with per-service
    status and summary statistics.

    Args:
        state: The current reporter agent state.

    Returns:
        State update with report and deactivation_checkpoints.
    """
    session_id = state["session_id"]
    step_results = state.get("step_results", [])
    migration_plan = state.get("migration_plan", {})

    logger.info("Generating report for session %s", session_id)

    try:
        report = await generate_report.ainvoke({
            "session_id": session_id,
            "step_results": step_results,
            "migration_plan": migration_plan,
        })
    except Exception as e:
        logger.error("Report generation failed: %s", e)
        return {"report": None, "error": f"Report generation failed: {e}"}

    # Identify services eligible for deactivation
    deactivation_checkpoints: list[dict[str, Any]] = []
    for svc in report.get("services", []):
        if svc.get("status") == "success":
            deactivation_checkpoints.append({
                "service_name": svc.get("source_name", ""),
                "service_id": svc.get("service_id", ""),
                "target_name": svc.get("target_name", ""),
                "approved": False,
            })

    return {
        "report": report,
        "deactivation_checkpoints": deactivation_checkpoints,
    }


async def present_deactivation_checkpoints(state: ReporterAgentState) -> dict[str, Any]:
    """Present source service deactivation options to the user.

    Shows which source services can be safely deactivated after
    successful migration.

    Args:
        state: The current reporter agent state.

    Returns:
        State update with deactivation summary message.
    """
    report = state.get("report")
    checkpoints = state.get("deactivation_checkpoints", [])

    if not report:
        return {
            "messages": [AIMessage(content=(
                "## Report Generation Failed\n\n"
                "Unable to generate the post-migration report. "
                "Please check the execution results."
            ))],
        }

    # Build report summary
    lines: list[str] = ["## Post-Migration Report\n"]
    lines.append(
        f"**Migrated:** {report.get('migrated_count', 0)} | "
        f"**Skipped:** {report.get('skipped_count', 0)} | "
        f"**Failed:** {report.get('failed_count', 0)}\n"
    )
    lines.append(f"**Total duration:** {report.get('total_duration_minutes', 0)} minutes\n")

    # Per-service results
    services = report.get("services", [])
    if services:
        lines.append("### Service Results\n")
        lines.append("| Source | Target | Status |")
        lines.append("|--------|--------|--------|")
        for svc in services:
            status_icon = {"success": "✓", "failed": "✗"}.get(svc.get("status", ""), "⊘")
            lines.append(
                f"| {svc.get('source_name', '?')} "
                f"| {svc.get('target_name', '?')} "
                f"| {status_icon} {svc.get('status', '?')} |"
            )
        lines.append("")

    # Deactivation section
    if checkpoints:
        lines.append("### Source Service Deactivation\n")
        lines.append(
            "The following source services were successfully migrated and "
            "can be deactivated:\n"
        )
        for i, cp in enumerate(checkpoints, 1):
            lines.append(f"{i}. **{cp['service_name']}** → {cp['target_name']}")

        lines.append(
            "\nReply with the numbers to deactivate, 'all' to deactivate all, "
            "or 'none' to skip deactivation."
        )
    else:
        lines.append(
            "\nNo services are eligible for deactivation at this time."
        )

    return {"messages": [AIMessage(content="\n".join(lines))]}


async def export_final_report(state: ReporterAgentState) -> dict[str, Any]:
    """Export the final report in the requested format.

    Writes the report to disk and returns the export path.

    Args:
        state: The current reporter agent state.

    Returns:
        State update with export_path and confirmation message.
    """
    report = state.get("report")
    export_format = state.get("export_format", "markdown")

    if not report:
        return {
            "export_path": None,
            "messages": [AIMessage(content="No report available to export.")],
        }

    try:
        result = await export_report.ainvoke({
            "report": report,
            "format": export_format,
        })
    except Exception as e:
        logger.error("Report export failed: %s", e)
        return {
            "export_path": None,
            "error": f"Export failed: {e}",
            "messages": [AIMessage(content=f"Failed to export report: {e}")],
        }

    export_path = result.get("path", "")

    if result.get("success"):
        return {
            "export_path": export_path,
            "messages": [AIMessage(content=(
                f"## Report Exported ✓\n\n"
                f"Format: {export_format}\n"
                f"Path: `{export_path}`\n\n"
                f"The migration is complete. Thank you for using Driftly!"
            ))],
        }
    else:
        return {
            "export_path": None,
            "messages": [AIMessage(content=(
                f"Failed to export report: {result.get('error', 'Unknown error')}"
            ))],
        }
