"""Health check endpoint.

Returns application version and deployment timestamp for monitoring
and deployment verification (Requirement 12.7).
"""

import os
from datetime import datetime, timezone

from fastapi import APIRouter

router = APIRouter(tags=["health"])

# Capture deployment timestamp at module load time (when the app starts)
_DEPLOYED_AT = os.environ.get(
    "DRIFTLY_DEPLOYED_AT",
    datetime.now(timezone.utc).isoformat(),
)

_VERSION = os.environ.get("DRIFTLY_VERSION", "0.1.0")


@router.get("/health")
async def health_check() -> dict:
    """Return application health status, version, and deployment timestamp.

    Returns a 200 response with JSON body containing:
    - status: always "ok" if the server is responding
    - version: application version from env or default
    - deployed_at: ISO 8601 timestamp of when the application was deployed
    """
    return {
        "status": "ok",
        "version": _VERSION,
        "deployed_at": _DEPLOYED_AT,
    }
