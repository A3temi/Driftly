"""Unit tests for the SSE progress stream endpoint."""

import asyncio
import json
from unittest.mock import AsyncMock, patch

import pytest

from api.routes.progress import (
    _session_events,
    event_generator,
    get_event_queue,
    publish_event,
)


@pytest.fixture(autouse=True)
def clear_session_events():
    """Clear global session events before and after each test."""
    _session_events.clear()
    yield
    _session_events.clear()


def test_get_event_queue_creates_new_queue():
    """get_event_queue creates a new queue for an unknown session."""
    queue = get_event_queue("session-1")
    assert isinstance(queue, asyncio.Queue)
    assert "session-1" in _session_events


def test_get_event_queue_returns_existing():
    """get_event_queue returns the same queue for repeated calls."""
    q1 = get_event_queue("session-1")
    q2 = get_event_queue("session-1")
    assert q1 is q2


@pytest.mark.asyncio
async def test_publish_event_adds_to_queue():
    """publish_event puts an event into the session queue."""
    await publish_event("sess-1", "step_started", {"step": "migrate-db"})

    queue = _session_events["sess-1"]
    event = await queue.get()
    assert event == {"event": "step_started", "data": {"step": "migrate-db"}}


@pytest.mark.asyncio
async def test_publish_event_multiple_types():
    """publish_event supports all defined event types."""
    event_types = [
        "step_started",
        "step_progress",
        "step_completed",
        "step_failed",
        "checkpoint",
        "rollback",
    ]
    for etype in event_types:
        await publish_event("sess-2", etype, {"type": etype})

    queue = _session_events["sess-2"]
    for etype in event_types:
        event = await queue.get()
        assert event["event"] == etype


@pytest.mark.asyncio
async def test_event_generator_yields_sse_format():
    """event_generator yields properly formatted SSE strings."""
    request = AsyncMock()
    request.is_disconnected = AsyncMock(return_value=False)

    # Pre-populate the queue
    await publish_event("sess-3", "step_started", {"step_id": "s1", "name": "Migrate DB"})

    gen = event_generator("sess-3", request)
    result = await gen.__anext__()

    expected_data = json.dumps({"step_id": "s1", "name": "Migrate DB"})
    assert result == f"event: step_started\ndata: {expected_data}\n\n"

    await gen.aclose()


@pytest.mark.asyncio
async def test_event_generator_keepalive_on_timeout():
    """event_generator sends a keepalive comment after timeout."""
    request = AsyncMock()
    # First call: not disconnected; second call (after keepalive): disconnected
    request.is_disconnected = AsyncMock(side_effect=[False, True])

    # Use a very short timeout by patching wait_for
    gen = event_generator("sess-4", request)

    # Patch asyncio.wait_for to immediately raise TimeoutError
    with patch("api.routes.progress.asyncio.wait_for", side_effect=asyncio.TimeoutError):
        result = await gen.__anext__()

    assert result == ": keepalive\n\n"

    await gen.aclose()


@pytest.mark.asyncio
async def test_event_generator_stops_on_disconnect():
    """event_generator stops when client disconnects."""
    request = AsyncMock()
    request.is_disconnected = AsyncMock(return_value=True)

    gen = event_generator("sess-5", request)

    events = []
    async for event in gen:
        events.append(event)

    assert events == []


@pytest.mark.asyncio
async def test_event_generator_cleanup_removes_empty_queue():
    """event_generator cleans up the session queue when done if empty."""
    request = AsyncMock()
    request.is_disconnected = AsyncMock(return_value=True)

    # Create queue first
    get_event_queue("sess-6")
    assert "sess-6" in _session_events

    gen = event_generator("sess-6", request)
    async for _ in gen:
        pass

    # Queue was empty so it should be cleaned up
    assert "sess-6" not in _session_events


@pytest.mark.asyncio
async def test_event_generator_no_cleanup_if_queue_has_items():
    """event_generator does NOT remove queue if it still has pending events."""
    request = AsyncMock()
    request.is_disconnected = AsyncMock(return_value=True)

    # Pre-populate with an event that won't be consumed
    await publish_event("sess-7", "step_progress", {"percent": 50})

    gen = event_generator("sess-7", request)
    async for _ in gen:
        pass

    # Queue still has items, should not be removed
    assert "sess-7" in _session_events
