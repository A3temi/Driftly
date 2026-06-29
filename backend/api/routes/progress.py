"""SSE endpoint for streaming migration execution progress.

Streams events to the frontend during migration execution:
- step_started: A migration step has begun
- step_progress: Progress update within a step (% complete, transfer speed)
- step_completed: A step finished successfully
- step_failed: A step failed (with error details)
- checkpoint: A checkpoint requires user approval
- rollback: A rollback is in progress or completed

Requirements: 7.5
"""

import asyncio
import json
from typing import AsyncGenerator

from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

router = APIRouter(tags=["progress"])

# In-memory event queues per session (will be replaced with proper pub/sub later)
_session_events: dict[str, asyncio.Queue] = {}


def get_event_queue(session_id: str) -> asyncio.Queue:
    """Get or create the event queue for a session.

    Args:
        session_id: The migration session identifier.

    Returns:
        The asyncio.Queue associated with the session.
    """
    if session_id not in _session_events:
        _session_events[session_id] = asyncio.Queue()
    return _session_events[session_id]


async def publish_event(session_id: str, event_type: str, data: dict) -> None:
    """Publish a progress event to a session's stream.

    This function is called by the migration executor agent to push
    events into the SSE stream for a given session.

    Args:
        session_id: The migration session identifier.
        event_type: One of step_started, step_progress, step_completed,
                    step_failed, checkpoint, rollback.
        data: Event payload dictionary containing event-specific details.
    """
    queue = get_event_queue(session_id)
    await queue.put({"event": event_type, "data": data})


async def event_generator(session_id: str, request: Request) -> AsyncGenerator[str, None]:
    """Generate SSE events for a session.

    Yields properly formatted Server-Sent Events. Sends a keepalive
    comment every 30 seconds if no events are available to prevent
    proxy/load-balancer timeouts.

    Args:
        session_id: The migration session identifier.
        request: The FastAPI request object (used for disconnect detection).

    Yields:
        SSE-formatted event strings.
    """
    queue = get_event_queue(session_id)

    try:
        while True:
            # Check if client disconnected
            if await request.is_disconnected():
                break

            try:
                event = await asyncio.wait_for(queue.get(), timeout=30.0)
                yield f"event: {event['event']}\ndata: {json.dumps(event['data'])}\n\n"
            except asyncio.TimeoutError:
                # Send keepalive comment to prevent connection timeout
                yield ": keepalive\n\n"
    except asyncio.CancelledError:
        pass
    finally:
        # Cleanup: remove queue if empty to avoid memory leaks
        if session_id in _session_events and _session_events[session_id].empty():
            del _session_events[session_id]


@router.get("/progress/{session_id}")
async def stream_progress(session_id: str, request: Request):
    """Stream migration progress events via Server-Sent Events.

    The frontend connects to this endpoint and receives a continuous
    stream of events while migration is executing. Events are formatted
    per the SSE specification (text/event-stream).

    Args:
        session_id: The migration session identifier.
        request: The incoming HTTP request.

    Returns:
        A StreamingResponse with text/event-stream media type.
    """
    return StreamingResponse(
        event_generator(session_id, request),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
