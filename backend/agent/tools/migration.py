"""Migration execution and rollback tools.

Provides @tool-decorated functions for executing migration steps,
rolling back failed steps, and verifying target services. All external
calls go through injectable executor functions for testability.

Requirements: 5.1, 5.2, 5.3
"""

import asyncio
import logging
from datetime import datetime, timezone
from typing import Any, Callable, Coroutine

from langchain_core.tools import tool

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Injectable executor functions (replace with mocks in tests)
# ---------------------------------------------------------------------------

_command_executor: Callable[..., Coroutine[Any, Any, dict[str, Any]]] | None = None
_service_verifier: Callable[..., Coroutine[Any, Any, dict[str, Any]]] | None = None


def set_command_executor(fn: Callable[..., Coroutine[Any, Any, dict[str, Any]]]) -> None:
    """Inject a command executor function for migration steps.

    Args:
        fn: An async callable that takes a command string and returns
            a dict with 'success' (bool), 'output' (str), and 'duration_seconds' (float).
    """
    global _command_executor
    _command_executor = fn


def set_service_verifier(fn: Callable[..., Coroutine[Any, Any, dict[str, Any]]]) -> None:
    """Inject a service verifier function.

    Args:
        fn: An async callable that takes (service_name, provider) and returns
            a dict with 'running' (bool), 'endpoint' (str), 'health_status' (str).
    """
    global _service_verifier
    _service_verifier = fn


def reset_executors() -> None:
    """Reset all injected executors to None (uses fallback behavior)."""
    global _command_executor, _service_verifier
    _command_executor = None
    _service_verifier = None


# ---------------------------------------------------------------------------
# Default (simulated) executor
# ---------------------------------------------------------------------------


async def _default_execute(command: str) -> dict[str, Any]:
    """Simulated command execution for development/testing."""
    await asyncio.sleep(0.1)  # Simulate work
    return {
        "success": True,
        "output": f"[simulated] Executed: {command}",
        "duration_seconds": 0.1,
    }


async def _default_verify(service_name: str, provider: str) -> dict[str, Any]:
    """Simulated service verification for development/testing."""
    await asyncio.sleep(0.05)
    return {
        "running": True,
        "endpoint": f"https://{service_name}.{provider}.example.com",
        "health_status": "healthy",
        "response_time_ms": 45,
    }


# ---------------------------------------------------------------------------
# Tool Definitions
# ---------------------------------------------------------------------------


@tool
async def execute_migration_step(step: dict) -> dict[str, Any]:
    """Execute a single migration step via CLI commands.

    Runs the migration command for a given step, tracking timing and
    success/failure. Uses the injected command executor or falls back
    to simulated execution.

    Args:
        step: Dict with migration step details including:
            - id: Step identifier
            - service_id: Service being migrated
            - source_name: Source service name
            - target_name: Target service name
            - transfer_method: Method of transfer (e.g., 'cli_copy', 'api_sync')
            - source_config: Source configuration dict
            - target_config: Target configuration dict

    Returns:
        Dict with 'step_id', 'status' ('success' or 'failed'),
        'started_at', 'completed_at', 'duration_seconds',
        'output', and optionally 'error'.
    """
    step_id = step.get("id", "unknown")
    source_name = step.get("source_name", "unknown")
    target_name = step.get("target_name", "unknown")
    transfer_method = step.get("transfer_method", "cli_copy")

    logger.info(
        "Executing migration step %s: %s → %s via %s",
        step_id,
        source_name,
        target_name,
        transfer_method,
    )

    started_at = datetime.now(timezone.utc).isoformat()
    executor = _command_executor or _default_execute

    # Build the command based on transfer method
    command = _build_migration_command(step)

    try:
        result = await executor(command)
        completed_at = datetime.now(timezone.utc).isoformat()

        if result.get("success"):
            logger.info("Step %s completed successfully", step_id)
            return {
                "step_id": step_id,
                "status": "success",
                "started_at": started_at,
                "completed_at": completed_at,
                "duration_seconds": result.get("duration_seconds", 0.0),
                "output": result.get("output", ""),
            }
        else:
            logger.warning("Step %s failed: %s", step_id, result.get("output"))
            return {
                "step_id": step_id,
                "status": "failed",
                "started_at": started_at,
                "completed_at": completed_at,
                "duration_seconds": result.get("duration_seconds", 0.0),
                "output": result.get("output", ""),
                "error": result.get("output", "Unknown error"),
            }

    except Exception as e:
        completed_at = datetime.now(timezone.utc).isoformat()
        logger.error("Step %s raised exception: %s", step_id, e)
        return {
            "step_id": step_id,
            "status": "failed",
            "started_at": started_at,
            "completed_at": completed_at,
            "duration_seconds": 0.0,
            "output": "",
            "error": str(e),
        }


@tool
async def rollback_step(step: dict) -> dict[str, Any]:
    """Execute rollback for a failed migration step.

    Runs the rollback commands associated with a migration step to
    restore the previous state after a failure.

    Args:
        step: Dict with step details including:
            - id: Step identifier
            - rollback_steps: List of rollback command strings
            - source_name: Source service name
            - target_name: Target service name

    Returns:
        Dict with 'step_id', 'status' ('rolled_back' or 'rollback_failed'),
        'rollback_outputs' (list of per-command results), and optionally 'error'.
    """
    step_id = step.get("id", "unknown")
    rollback_commands = step.get("rollback_steps", [])

    logger.info("Rolling back step %s (%d commands)", step_id, len(rollback_commands))

    if not rollback_commands:
        return {
            "step_id": step_id,
            "status": "rolled_back",
            "rollback_outputs": [],
            "note": "No rollback commands defined for this step.",
        }

    executor = _command_executor or _default_execute
    outputs: list[dict[str, Any]] = []
    all_success = True

    for i, cmd in enumerate(rollback_commands):
        try:
            result = await executor(cmd)
            outputs.append({
                "command_index": i,
                "command": cmd,
                "success": result.get("success", False),
                "output": result.get("output", ""),
            })
            if not result.get("success"):
                all_success = False
                logger.warning("Rollback command %d failed for step %s", i, step_id)
        except Exception as e:
            outputs.append({
                "command_index": i,
                "command": cmd,
                "success": False,
                "output": str(e),
            })
            all_success = False

    status = "rolled_back" if all_success else "rollback_failed"
    logger.info("Rollback for step %s: %s", step_id, status)

    result_dict: dict[str, Any] = {
        "step_id": step_id,
        "status": status,
        "rollback_outputs": outputs,
    }

    if not all_success:
        failed_cmds = [o for o in outputs if not o["success"]]
        result_dict["error"] = f"{len(failed_cmds)} rollback command(s) failed"

    return result_dict


@tool
async def verify_target_service(service_name: str, provider: str = "alibaba") -> dict[str, Any]:
    """Verify a service is running on the target cloud.

    Checks that a migrated service is accessible and healthy on the
    target provider after migration.

    Args:
        service_name: Name of the service to verify.
        provider: Target cloud provider (default 'alibaba').

    Returns:
        Dict with 'service_name', 'provider', 'running' (bool),
        'endpoint', 'health_status', and 'response_time_ms'.
    """
    logger.info("Verifying service %s on %s", service_name, provider)

    verifier = _service_verifier or _default_verify

    try:
        result = await verifier(service_name, provider)
        return {
            "service_name": service_name,
            "provider": provider,
            "running": result.get("running", False),
            "endpoint": result.get("endpoint", ""),
            "health_status": result.get("health_status", "unknown"),
            "response_time_ms": result.get("response_time_ms", 0),
        }
    except Exception as e:
        logger.error("Verification failed for %s on %s: %s", service_name, provider, e)
        return {
            "service_name": service_name,
            "provider": provider,
            "running": False,
            "endpoint": "",
            "health_status": "unreachable",
            "response_time_ms": 0,
            "error": str(e),
        }


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _build_migration_command(step: dict) -> str:
    """Build a CLI command string from a migration step definition.

    Args:
        step: Migration step dict with transfer_method, source_config,
              and target_config.

    Returns:
        The command string to execute.
    """
    method = step.get("transfer_method", "cli_copy")
    source_config = step.get("source_config", {})
    target_config = step.get("target_config", {})

    if method == "cli_copy":
        src = source_config.get("resource_path", "/tmp/source")
        dst = target_config.get("resource_path", "/tmp/target")
        return f"rsync -avz {src} {dst}"
    elif method == "api_sync":
        src_endpoint = source_config.get("endpoint", "")
        dst_endpoint = target_config.get("endpoint", "")
        return f"curl -X POST {dst_endpoint}/import --data-source {src_endpoint}"
    elif method == "db_dump_restore":
        src_conn = source_config.get("connection_string", "")
        dst_conn = target_config.get("connection_string", "")
        return f"pg_dump '{src_conn}' | psql '{dst_conn}'"
    else:
        return f"echo 'Executing {method} for step {step.get('id', 'unknown')}'"


# ---------------------------------------------------------------------------
# Tool Collection
# ---------------------------------------------------------------------------

migration_tools = [execute_migration_step, rollback_step, verify_target_service]
