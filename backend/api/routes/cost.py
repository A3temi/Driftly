"""Cost comparison and analysis routes.

Provides endpoints for retrieving cost comparison data between
the source cloud provider and Alibaba Cloud (target).
"""

from fastapi import APIRouter
from pydantic import BaseModel, Field

from agent.shared.models import CostComparison, CostReport
from api.dependencies import Neo4jDep, SessionIdDep

router = APIRouter(prefix="/sessions/{session_id}/cost", tags=["cost"])


# --- Response Models ---


class CostReportResponse(BaseModel):
    """Response model for cost comparison data."""

    total_current: float = Field(description="Total current monthly cost (USD)")
    total_projected: float = Field(
        description="Total projected monthly cost on Alibaba Cloud (USD)"
    )
    total_savings: float = Field(description="Total monthly savings amount (USD)")
    total_savings_percent: float = Field(description="Total savings as percentage")
    per_service: list[CostComparison] = Field(
        default_factory=list,
        description="Per-service cost breakdown sorted by savings descending",
    )
    unmapped_services: list[str] = Field(
        default_factory=list,
        description="Services with no Alibaba Cloud equivalent",
    )
    currency: str = Field(default="USD", description="Billing currency")
    billing_period_days: int = Field(
        default=30, description="Billing period in days"
    )


# --- Endpoints ---


@router.get("")
async def get_cost_report(
    session_id: SessionIdDep, neo4j: Neo4jDep
) -> CostReportResponse:
    """Get cost comparison report for the session.

    Returns the full cost analysis including per-service comparisons,
    total savings, and any unmapped services. Data is populated by the
    Cost Analyst Agent during the cost analysis phase.
    """
    # Placeholder: return empty cost report until agent populates data
    # Actual implementation will retrieve cost data from session state
    return CostReportResponse(
        total_current=0.0,
        total_projected=0.0,
        total_savings=0.0,
        total_savings_percent=0.0,
        per_service=[],
        unmapped_services=[],
        currency="USD",
        billing_period_days=30,
    )
