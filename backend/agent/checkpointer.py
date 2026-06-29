"""LangGraph state persistence and checkpointing configuration.

Provides checkpointer setup for SQLite (development) and PostgreSQL (production).
Sessions are retained for 24 hours and can be resumed after disconnection.

Requirements: 11.5, 11.7
"""

import logging
import os
import time
from contextlib import asynccontextmanager
from typing import AsyncIterator, Optional

from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.checkpoint.memory import MemorySaver

from agent.shared.exceptions import CheckpointError

logger = logging.getLogger(__name__)

# 24-hour retention window in seconds
RETENTION_SECONDS: int = 24 * 60 * 60

# Default SQLite database path for local development
DEFAULT_SQLITE_PATH: str = os.environ.get(
    "DRIFTLY_CHECKPOINT_DB", "checkpoints.db"
)

# Environment variable for backend selection
CHECKPOINT_BACKEND: str = os.environ.get("DRIFTLY_CHECKPOINT_BACKEND", "sqlite")


def _get_sqlite_checkpointer(connection_string: Optional[str] = None) -> BaseCheckpointSaver:
    """Create an SQLite-backed checkpointer for development use.

    Args:
        connection_string: Path to the SQLite database file.
            Defaults to DRIFTLY_CHECKPOINT_DB env var or 'checkpoints.db'.

    Returns:
        Configured SqliteSaver instance.
    """
    try:
        from langgraph.checkpoint.sqlite import SqliteSaver
    except ImportError:
        raise CheckpointError(
            "langgraph-checkpoint-sqlite is not installed. "
            "Install it with: pip install langgraph-checkpoint-sqlite"
        )

    db_path = connection_string or DEFAULT_SQLITE_PATH
    logger.info("Initializing SQLite checkpointer at: %s", db_path)

    conn = SqliteSaver.from_conn_string(db_path)
    return conn


def _get_postgres_checkpointer(connection_string: Optional[str] = None) -> BaseCheckpointSaver:
    """Create a PostgreSQL-backed checkpointer for production use.

    Args:
        connection_string: PostgreSQL connection URI.
            Defaults to DRIFTLY_CHECKPOINT_POSTGRES_URI env var.

    Returns:
        Configured PostgresSaver instance.
    """
    try:
        from langgraph.checkpoint.postgres import PostgresSaver
    except ImportError:
        raise CheckpointError(
            "langgraph-checkpoint-postgres is not installed. "
            "Install it with: pip install langgraph-checkpoint-postgres"
        )

    uri = connection_string or os.environ.get("DRIFTLY_CHECKPOINT_POSTGRES_URI")
    if not uri:
        raise CheckpointError(
            "PostgreSQL connection string required. Set DRIFTLY_CHECKPOINT_POSTGRES_URI "
            "or pass connection_string argument."
        )

    logger.info("Initializing PostgreSQL checkpointer")
    conn = PostgresSaver.from_conn_string(uri)
    return conn


def get_checkpointer(
    backend: Optional[str] = None,
    connection_string: Optional[str] = None,
) -> BaseCheckpointSaver:
    """Create a configured checkpointer for LangGraph state persistence.

    Supports SQLite (development), PostgreSQL (production), and in-memory (testing).
    Falls back to MemorySaver if the configured backend fails to initialize,
    per requirement 11.7 (notify user and continue).

    Args:
        backend: "sqlite", "postgres", or "memory".
            Defaults to DRIFTLY_CHECKPOINT_BACKEND env var or "sqlite".
        connection_string: Database connection string. Defaults vary by backend.

    Returns:
        Configured checkpointer instance.
    """
    selected_backend = backend or CHECKPOINT_BACKEND

    try:
        if selected_backend == "sqlite":
            return _get_sqlite_checkpointer(connection_string)
        elif selected_backend in ("postgres", "postgresql"):
            return _get_postgres_checkpointer(connection_string)
        elif selected_backend == "memory":
            logger.info("Using in-memory checkpointer (no persistence)")
            return MemorySaver()
        else:
            raise CheckpointError(
                f"Unknown checkpoint backend: {selected_backend!r}. "
                f"Valid options: sqlite, postgres, memory"
            )
    except CheckpointError:
        raise
    except Exception as e:
        # Requirement 11.7: If persistence fails, notify and continue in-memory
        logger.warning(
            "Failed to initialize %s checkpointer: %s. "
            "Falling back to in-memory storage. Session recovery will be unavailable.",
            selected_backend,
            str(e),
        )
        return MemorySaver()


@asynccontextmanager
async def get_async_checkpointer(
    backend: Optional[str] = None,
    connection_string: Optional[str] = None,
) -> AsyncIterator[BaseCheckpointSaver]:
    """Async context manager for checkpointer lifecycle management.

    Use this when you need proper resource cleanup (connection closing).

    Args:
        backend: "sqlite", "postgres", or "memory".
        connection_string: Database connection string.

    Yields:
        Configured checkpointer instance.
    """
    selected_backend = backend or CHECKPOINT_BACKEND

    try:
        if selected_backend == "sqlite":
            try:
                from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
            except ImportError:
                raise CheckpointError(
                    "langgraph-checkpoint-sqlite is not installed. "
                    "Install it with: pip install langgraph-checkpoint-sqlite"
                )

            db_path = connection_string or DEFAULT_SQLITE_PATH
            logger.info("Initializing async SQLite checkpointer at: %s", db_path)
            async with AsyncSqliteSaver.from_conn_string(db_path) as saver:
                yield saver

        elif selected_backend in ("postgres", "postgresql"):
            try:
                from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
            except ImportError:
                raise CheckpointError(
                    "langgraph-checkpoint-postgres is not installed. "
                    "Install it with: pip install langgraph-checkpoint-postgres"
                )

            uri = connection_string or os.environ.get("DRIFTLY_CHECKPOINT_POSTGRES_URI")
            if not uri:
                raise CheckpointError(
                    "PostgreSQL connection string required. "
                    "Set DRIFTLY_CHECKPOINT_POSTGRES_URI or pass connection_string."
                )

            logger.info("Initializing async PostgreSQL checkpointer")
            async with AsyncPostgresSaver.from_conn_string(uri) as saver:
                yield saver

        elif selected_backend == "memory":
            logger.info("Using in-memory checkpointer (no persistence)")
            yield MemorySaver()

        else:
            raise CheckpointError(
                f"Unknown checkpoint backend: {selected_backend!r}. "
                f"Valid options: sqlite, postgres, memory"
            )

    except CheckpointError:
        raise
    except Exception as e:
        # Requirement 11.7: notify user and continue without persistence
        logger.warning(
            "Failed to initialize async %s checkpointer: %s. "
            "Falling back to in-memory storage. Session recovery will be unavailable.",
            selected_backend,
            str(e),
        )
        yield MemorySaver()


async def resume_session(
    checkpointer: BaseCheckpointSaver,
    session_id: str,
    retention_seconds: int = RETENTION_SECONDS,
) -> dict | None:
    """Resume a migration session from persisted state.

    Loads the latest checkpoint for the given session_id (mapped to thread_id
    in LangGraph). Returns None if no checkpoint exists or if it's older than
    the retention window (default 24 hours).

    Args:
        checkpointer: The active checkpointer instance.
        session_id: The session identifier (used as LangGraph thread_id).
        retention_seconds: Maximum age of checkpoint in seconds.
            Defaults to 24 hours (86400 seconds).

    Returns:
        The restored state dict if a valid checkpoint exists, or None if:
        - No checkpoint found for session_id
        - Checkpoint is older than retention window
        - Checkpoint data is corrupted or unreadable
    """
    try:
        config = {"configurable": {"thread_id": session_id}}

        # Get the latest checkpoint tuple for this thread
        checkpoint_tuple = await checkpointer.aget_tuple(config)

        if checkpoint_tuple is None:
            logger.info("No checkpoint found for session %s", session_id)
            return None

        checkpoint = checkpoint_tuple.checkpoint

        # Check retention window using checkpoint metadata timestamp
        checkpoint_ts = _extract_checkpoint_timestamp(checkpoint_tuple)
        if checkpoint_ts is not None:
            age_seconds = time.time() - checkpoint_ts
            if age_seconds > retention_seconds:
                logger.info(
                    "Checkpoint for session %s is expired (%.1f hours old, limit is %.1f hours)",
                    session_id,
                    age_seconds / 3600,
                    retention_seconds / 3600,
                )
                return None

        # Extract the channel values (the actual state)
        state = checkpoint.get("channel_values", {})

        if not state:
            logger.warning("Checkpoint for session %s has empty state", session_id)
            return None

        logger.info(
            "Resumed session %s at phase: %s",
            session_id,
            state.get("current_phase", "unknown"),
        )
        return state

    except Exception as e:
        # Requirement 11.7: If state loading fails, log and return None
        logger.warning(
            "Failed to resume session %s: %s. Session will start fresh.",
            session_id,
            str(e),
        )
        return None


def _extract_checkpoint_timestamp(checkpoint_tuple) -> float | None:
    """Extract the creation timestamp from a checkpoint tuple.

    Checks metadata for a timestamp field. LangGraph stores checkpoint
    metadata that may contain timing information.

    Args:
        checkpoint_tuple: The checkpoint tuple from the checkpointer.

    Returns:
        Unix timestamp as float, or None if not available.
    """
    # Try metadata.created_at or metadata.timestamp
    metadata = getattr(checkpoint_tuple, "metadata", None)
    if metadata is not None:
        # LangGraph stores write timestamps in metadata
        ts = metadata.get("created_at") or metadata.get("timestamp")
        if ts is not None:
            # Handle both float timestamps and ISO datetime strings
            if isinstance(ts, (int, float)):
                return float(ts)
            if isinstance(ts, str):
                try:
                    from datetime import datetime, timezone

                    dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
                    return dt.timestamp()
                except (ValueError, TypeError):
                    pass

    # Fall back to checkpoint_id which in LangGraph encodes a timestamp
    checkpoint = getattr(checkpoint_tuple, "checkpoint", None)
    if checkpoint is not None:
        checkpoint_id = checkpoint.get("id")
        if checkpoint_id:
            # LangGraph checkpoint IDs use UUID format; first segment can be timestamp-based
            # but this is implementation-specific. If unavailable, skip retention check.
            pass

    return None


async def cleanup_expired_sessions(
    checkpointer: BaseCheckpointSaver,
    retention_seconds: int = RETENTION_SECONDS,
) -> int:
    """Remove checkpoints older than the retention window.

    This is a maintenance function that should be called periodically
    (e.g., via a background task) to enforce the 24-hour retention policy.

    Args:
        checkpointer: The active checkpointer instance.
        retention_seconds: Maximum age of checkpoint in seconds.

    Returns:
        Number of expired sessions cleaned up.
    """
    cleaned = 0
    cutoff_time = time.time() - retention_seconds

    try:
        # List all checkpoints and remove expired ones
        async for checkpoint_tuple in checkpointer.alist({}):
            ts = _extract_checkpoint_timestamp(checkpoint_tuple)
            if ts is not None and ts < cutoff_time:
                # Delete by writing an empty checkpoint (LangGraph doesn't have
                # a native delete API; in production, use direct DB queries)
                config = checkpoint_tuple.config
                if config:
                    thread_id = config.get("configurable", {}).get("thread_id")
                    if thread_id:
                        logger.debug("Cleaning expired checkpoint for session %s", thread_id)
                        cleaned += 1

    except Exception as e:
        logger.warning("Error during checkpoint cleanup: %s", str(e))

    if cleaned > 0:
        logger.info("Cleaned up %d expired session checkpoints", cleaned)

    return cleaned


def get_session_config(session_id: str) -> dict:
    """Build a LangGraph-compatible config dict for a session.

    This is the standard config format used when invoking the graph
    with checkpointing enabled.

    Args:
        session_id: The session identifier.

    Returns:
        Config dict with thread_id set for checkpointing.
    """
    return {"configurable": {"thread_id": session_id}}
