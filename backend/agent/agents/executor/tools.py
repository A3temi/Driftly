"""LangGraph @tool functions for migration execution.

Re-exports the migration tools and adds executor-specific tools for
progress tracking and checkpoint management.

Requirements: 5.1, 5.2, 5.3
"""

import logging
from typing import Any

from langchain_core.tools import tool

from agent.tools.host import check_disk_space
from agent.tools.migration import (
    execute_migration_step,
    rollback_step,
    verify_target_service,
)

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# SSE Progress Publisher (injectable for testing)
# ---------------------------------------------------------------------------

_progress_publisher: Any = None


def set_progress_publisher(publisher: Any) -> None:
    """Inject a progress publisher for SSE events.

    Args:
        publisher: An object with an async `publish(event_type, data)` method.
    """
    global _progress_publisher
    _progress_publisher = publisher


async def _publish_progress(event_type: str, data: dict[str, Any]) -> None:
    """Publish a progress event via SSE."""
    if _progress_publisher is not None:
        try:
            await _progress_publisher.publish(event_type, data)
        except Exception as e:
            logger.warning("Failed to publish progress event: %s", e)


# ---------------------------------------------------------------------------
# Executor-Specific Tools
# ---------------------------------------------------------------------------


@tool
async def publish_step_progress(
    session_id: str,
    step_id: str,
    status: str,
    progress_percent: float,
    message: str,
) -> dict[str, Any]:
    """Publish execution progress via SSE for the frontend dashboard.

    Sends a real-time progress event that the frontend can display
    to the user.

    Args:
        session_id: The migration session identifier.
        step_id: Current step identifier.
        status: Step status ('executing', 'completed', 'failed', 'rolling_back').
        progress_percent: Overall progress percentage (0-100).
        message: Human-readable status message.

    Returns:
        Dict confirming the event was published.
    """
    event_data = {
        "session_id": session_id,
        "step_id": step_id,
        "status": status,
        "progress_percent": progress_percent,
        "message": message,
    }

    await _publish_progress("migration_progress", event_data)

    logger.info(
        "Progress [%s]: step=%s status=%s progress=%.1f%%",
        session_id,
        step_id,
        status,
        progress_percent,
    )

    return {"published": True, **event_data}


# ---------------------------------------------------------------------------
# Tool Collection
# ---------------------------------------------------------------------------

executor_tools = [
    execute_migration_step,
    rollback_step,
    verify_target_service,
    check_disk_space,
    publish_step_progress,
]
