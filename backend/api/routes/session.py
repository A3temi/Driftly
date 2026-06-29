"""Session management routes.

Provides endpoints for creating and retrieving migration sessions.
"""

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter
from pydantic import BaseModel, Field

from agent.shared.models import Phase
from api.dependencies import Neo4jDep, SessionIdDep

router = APIRouter(prefix="/sessions", tags=["sessions"])


# --- Response Models ---


class SessionResponse(BaseModel):
    """Response model for session data."""

    id: str = Field(description="Unique session identifier")
    current_phase: Phase = Field(description="Current workflow phase")
    source_cloud: str | None = Field(default=None, description="Source cloud provider")
    project_id: str | None = Field(default=None, description="Selected project ID")
    created_at: str = Field(description="ISO timestamp of session creation")


# --- Endpoints ---


@router.post("", status_code=201)
async def create_session(neo4j: Neo4jDep) -> SessionResponse:
    """Create a new migration session.

    Generates a unique session ID and initializes the session in the
    onboarding phase. The actual agent logic will be wired in later.
    """
    session_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()

    return SessionResponse(
        id=session_id,
        current_phase=Phase.ONBOARDING,
        source_cloud=None,
        project_id=None,
        created_at=now,
    )


@router.get("/{session_id}")
async def get_session(session_id: SessionIdDep, neo4j: Neo4jDep) -> SessionResponse:
    """Get session status and current phase.

    Returns the session's current state including phase, source cloud,
    and project information. Returns placeholder data until agent
    logic is integrated.
    """
    # Placeholder: return a session in onboarding phase
    # Actual implementation will query state from LangGraph checkpointer
    return SessionResponse(
        id=session_id,
        current_phase=Phase.ONBOARDING,
        source_cloud=None,
        project_id=None,
        created_at=datetime.now(timezone.utc).isoformat(),
    )
