"""Host machine tools for disk space checks and system operations.

Provides @tool-decorated functions for querying host machine resources
during migration execution. Uses shutil for portable disk space checks.

Requirements: 5.3
"""

import logging
import shutil
from typing import Any

from langchain_core.tools import tool

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Injectable system functions (replace with mocks in tests)
# ---------------------------------------------------------------------------

_disk_usage_fn = shutil.disk_usage


def set_disk_usage_fn(fn: Any) -> None:
    """Inject a disk usage function for testing.

    Args:
        fn: A callable matching shutil.disk_usage signature —
            takes a path string, returns (total, used, free) in bytes.
    """
    global _disk_usage_fn
    _disk_usage_fn = fn


def reset_disk_usage_fn() -> None:
    """Reset the disk usage function to the real implementation."""
    global _disk_usage_fn
    _disk_usage_fn = shutil.disk_usage


# ---------------------------------------------------------------------------
# Tool Definitions
# ---------------------------------------------------------------------------


@tool
def check_disk_space(path: str = "/") -> dict[str, Any]:
    """Check available disk space on the host machine.

    Reports total, used, and free disk space for the given path.
    Used during migration execution to ensure sufficient space
    for data transfers and temporary files.

    Args:
        path: Filesystem path to check (default '/').

    Returns:
        Dict with 'path', 'total_gb', 'used_gb', 'free_gb',
        'used_percent', and 'sufficient' (True if >10GB free).
    """
    try:
        usage = _disk_usage_fn(path)
        total_gb = round(usage.total / (1024**3), 2)
        used_gb = round(usage.used / (1024**3), 2)
        free_gb = round(usage.free / (1024**3), 2)
        used_percent = round((usage.used / usage.total) * 100, 1) if usage.total > 0 else 0.0

        result = {
            "path": path,
            "total_gb": total_gb,
            "used_gb": used_gb,
            "free_gb": free_gb,
            "used_percent": used_percent,
            "sufficient": free_gb >= 10.0,
        }

        logger.info(
            "Disk space check for %s: %.1fGB free of %.1fGB total (%.1f%% used)",
            path,
            free_gb,
            total_gb,
            used_percent,
        )
        return result

    except OSError as e:
        logger.error("Failed to check disk space for path %s: %s", path, e)
        return {
            "path": path,
            "error": str(e),
            "total_gb": 0.0,
            "used_gb": 0.0,
            "free_gb": 0.0,
            "used_percent": 0.0,
            "sufficient": False,
        }


# ---------------------------------------------------------------------------
# Tool Collection
# ---------------------------------------------------------------------------

host_tools = [check_disk_space]
