"""Unit tests for state persistence and checkpointing."""

import time
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from agent.checkpointer import (
    RETENTION_SECONDS,
    _extract_checkpoint_timestamp,
    get_checkpointer,
    get_session_config,
    resume_session,
)
from agent.shared.exceptions import CheckpointError


def test_get_checkpointer_memory_backend():
    """Memory backend returns a MemorySaver without external dependencies."""
    from langgraph.checkpoint.memory import MemorySaver

    saver = get_checkpointer(backend="memory")
    assert isinstance(saver, MemorySaver)


def test_get_checkpointer_unknown_backend_raises():
    """Unknown backend raises CheckpointError."""
    with pytest.raises(CheckpointError, match="Unknown checkpoint backend"):
        get_checkpointer(backend="redis")


def test_get_checkpointer_sqlite_init_failure_falls_back():
    """SQLite backend falls back to MemorySaver on init error (requirement 11.7)."""
    from langgraph.checkpoint.memory import MemorySaver

    with patch(
        "agent.checkpointer._get_sqlite_checkpointer",
        side_effect=RuntimeError("disk full"),
    ):
        saver = get_checkpointer(backend="sqlite")
        assert isinstance(saver, MemorySaver)


def test_get_checkpointer_postgres_no_connection_string():
    """Postgres backend with no URI raises CheckpointError."""
    mock_module = MagicMock()
    with patch.dict(
        "sys.modules",
        {"langgraph.checkpoint.postgres": mock_module},
    ):
        with patch.dict("os.environ", {"DRIFTLY_CHECKPOINT_POSTGRES_URI": ""}, clear=False):
            with pytest.raises(CheckpointError, match="connection string required"):
                from agent.checkpointer import _get_postgres_checkpointer

                _get_postgres_checkpointer(connection_string=None)


def test_get_session_config():
    """get_session_config produces the correct LangGraph config format."""
    config = get_session_config("session-abc-123")
    assert config == {"configurable": {"thread_id": "session-abc-123"}}


def test_retention_seconds_is_24_hours():
    """Retention window is exactly 24 hours."""
    assert RETENTION_SECONDS == 86400


class TestExtractCheckpointTimestamp:
    """Tests for _extract_checkpoint_timestamp helper."""

    def test_extracts_float_from_metadata(self):
        """Extracts numeric timestamp from metadata.created_at."""
        mock_tuple = MagicMock()
        mock_tuple.metadata = {"created_at": 1700000000.0}

        ts = _extract_checkpoint_timestamp(mock_tuple)
        assert ts == 1700000000.0

    def test_extracts_iso_string_from_metadata(self):
        """Extracts and converts ISO datetime string from metadata."""
        mock_tuple = MagicMock()
        mock_tuple.metadata = {"created_at": "2024-01-15T10:00:00+00:00"}

        ts = _extract_checkpoint_timestamp(mock_tuple)
        assert ts is not None
        assert isinstance(ts, float)

    def test_returns_none_when_no_metadata(self):
        """Returns None when checkpoint tuple has no metadata."""
        mock_tuple = MagicMock()
        mock_tuple.metadata = None
        mock_tuple.checkpoint = {}

        ts = _extract_checkpoint_timestamp(mock_tuple)
        assert ts is None

    def test_returns_none_when_no_timestamp_field(self):
        """Returns None when metadata has no recognized timestamp key."""
        mock_tuple = MagicMock()
        mock_tuple.metadata = {"some_other_field": "value"}
        mock_tuple.checkpoint = {}

        ts = _extract_checkpoint_timestamp(mock_tuple)
        assert ts is None


class TestResumeSession:
    """Tests for session resumption logic."""

    @pytest.mark.asyncio
    async def test_returns_none_when_no_checkpoint(self):
        """Returns None when no checkpoint exists for the session."""
        checkpointer = AsyncMock()
        checkpointer.aget_tuple = AsyncMock(return_value=None)

        result = await resume_session(checkpointer, "nonexistent-session")
        assert result is None

    @pytest.mark.asyncio
    async def test_returns_state_for_valid_checkpoint(self):
        """Returns state dict when a valid, non-expired checkpoint exists."""
        mock_state = {
            "session_id": "test-session",
            "current_phase": "discovery",
            "messages": [],
        }
        mock_checkpoint = {"channel_values": mock_state}
        mock_tuple = MagicMock()
        mock_tuple.checkpoint = mock_checkpoint
        mock_tuple.metadata = {"created_at": time.time() - 100}  # 100 seconds ago

        checkpointer = AsyncMock()
        checkpointer.aget_tuple = AsyncMock(return_value=mock_tuple)

        result = await resume_session(checkpointer, "test-session")
        assert result == mock_state

    @pytest.mark.asyncio
    async def test_returns_none_for_expired_checkpoint(self):
        """Returns None when checkpoint is older than 24 hours."""
        mock_state = {"session_id": "old-session", "current_phase": "cost"}
        mock_checkpoint = {"channel_values": mock_state}
        mock_tuple = MagicMock()
        mock_tuple.checkpoint = mock_checkpoint
        # 25 hours ago — expired
        mock_tuple.metadata = {"created_at": time.time() - (25 * 3600)}

        checkpointer = AsyncMock()
        checkpointer.aget_tuple = AsyncMock(return_value=mock_tuple)

        result = await resume_session(checkpointer, "old-session")
        assert result is None

    @pytest.mark.asyncio
    async def test_returns_none_for_empty_state(self):
        """Returns None when checkpoint has empty channel_values."""
        mock_checkpoint = {"channel_values": {}}
        mock_tuple = MagicMock()
        mock_tuple.checkpoint = mock_checkpoint
        mock_tuple.metadata = {"created_at": time.time()}

        checkpointer = AsyncMock()
        checkpointer.aget_tuple = AsyncMock(return_value=mock_tuple)

        result = await resume_session(checkpointer, "empty-session")
        assert result is None

    @pytest.mark.asyncio
    async def test_returns_none_on_exception(self):
        """Returns None gracefully when checkpointer raises (requirement 11.7)."""
        checkpointer = AsyncMock()
        checkpointer.aget_tuple = AsyncMock(side_effect=RuntimeError("DB down"))

        result = await resume_session(checkpointer, "broken-session")
        assert result is None

    @pytest.mark.asyncio
    async def test_custom_retention_window(self):
        """Respects custom retention_seconds parameter."""
        mock_state = {"session_id": "custom-session", "current_phase": "onboarding"}
        mock_checkpoint = {"channel_values": mock_state}
        mock_tuple = MagicMock()
        mock_tuple.checkpoint = mock_checkpoint
        # 2 hours ago
        mock_tuple.metadata = {"created_at": time.time() - 7200}

        checkpointer = AsyncMock()
        checkpointer.aget_tuple = AsyncMock(return_value=mock_tuple)

        # With 1-hour retention, this should be expired
        result = await resume_session(checkpointer, "custom-session", retention_seconds=3600)
        assert result is None

        # With 3-hour retention, this should be valid
        result = await resume_session(checkpointer, "custom-session", retention_seconds=10800)
        assert result == mock_state

    @pytest.mark.asyncio
    async def test_no_timestamp_skips_retention_check(self):
        """When no timestamp is available, returns state without expiry check."""
        mock_state = {"session_id": "no-ts-session", "current_phase": "plan"}
        mock_checkpoint = {"channel_values": mock_state}
        mock_tuple = MagicMock()
        mock_tuple.checkpoint = mock_checkpoint
        mock_tuple.metadata = {}  # No timestamp fields

        checkpointer = AsyncMock()
        checkpointer.aget_tuple = AsyncMock(return_value=mock_tuple)

        result = await resume_session(checkpointer, "no-ts-session")
        assert result == mock_state
