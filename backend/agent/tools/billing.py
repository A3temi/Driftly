"""Billing and cost retrieval tools for source cloud providers.

Provides @tool-decorated functions for retrieving billing and usage data
from GCP and AWS. Designed with dependency injection for testability —
all external calls go through injectable client functions.

Requirements: 2.1
"""

import asyncio
import logging
from typing import Any

from langchain_core.tools import tool

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Injectable client functions (replace with mocks in tests)
# ---------------------------------------------------------------------------

_billing_client: Any = None


def set_billing_client(client: Any) -> None:
    """Inject a billing client for real API calls.

    Args:
        client: An object with async methods `get_billing(project_id, provider)`
                and `get_usage(service_id, provider, days)`.
    """
    global _billing_client
    _billing_client = client


# ---------------------------------------------------------------------------
# Sample / Fallback Data
# ---------------------------------------------------------------------------

_SAMPLE_BILLING: dict[str, list[dict[str, Any]]] = {
    "gcp": [
        {
            "service_id": "gce-instance-1",
            "service_name": "Compute Engine",
            "category": "compute",
            "usage": 730.0,
            "unit": "hours",
            "unit_price": 0.12,
            "monthly_cost": 87.60,
            "region": "us-central1",
        },
        {
            "service_id": "gcs-bucket-1",
            "service_name": "Cloud Storage",
            "category": "storage",
            "usage": 500.0,
            "unit": "GB",
            "unit_price": 0.026,
            "monthly_cost": 13.00,
            "region": "us-central1",
        },
        {
            "service_id": "cloudsql-1",
            "service_name": "Cloud SQL",
            "category": "database",
            "usage": 730.0,
            "unit": "hours",
            "unit_price": 0.17,
            "monthly_cost": 124.10,
            "region": "us-central1",
        },
        {
            "service_id": "cloud-functions-1",
            "service_name": "Cloud Functions",
            "category": "serverless",
            "usage": 2_000_000.0,
            "unit": "invocations",
            "unit_price": 0.0000004,
            "monthly_cost": 0.80,
            "region": "us-central1",
        },
    ],
    "aws": [
        {
            "service_id": "ec2-instance-1",
            "service_name": "EC2",
            "category": "compute",
            "usage": 730.0,
            "unit": "hours",
            "unit_price": 0.10,
            "monthly_cost": 73.00,
            "region": "us-east-1",
        },
        {
            "service_id": "s3-bucket-1",
            "service_name": "S3",
            "category": "storage",
            "usage": 500.0,
            "unit": "GB",
            "unit_price": 0.023,
            "monthly_cost": 11.50,
            "region": "us-east-1",
        },
        {
            "service_id": "rds-instance-1",
            "service_name": "RDS",
            "category": "database",
            "usage": 730.0,
            "unit": "hours",
            "unit_price": 0.145,
            "monthly_cost": 105.85,
            "region": "us-east-1",
        },
        {
            "service_id": "lambda-1",
            "service_name": "Lambda",
            "category": "serverless",
            "usage": 2_000_000.0,
            "unit": "invocations",
            "unit_price": 0.0000002,
            "monthly_cost": 0.40,
            "region": "us-east-1",
        },
    ],
}

_SAMPLE_USAGE: dict[str, dict[str, Any]] = {
    "gce-instance-1": {
        "avg_cpu_percent": 45.2,
        "avg_memory_percent": 62.1,
        "peak_cpu_percent": 89.0,
        "network_egress_gb": 120.5,
        "uptime_percent": 99.8,
    },
    "ec2-instance-1": {
        "avg_cpu_percent": 38.7,
        "avg_memory_percent": 55.3,
        "peak_cpu_percent": 78.0,
        "network_egress_gb": 95.2,
        "uptime_percent": 99.9,
    },
}


# ---------------------------------------------------------------------------
# Tool Definitions
# ---------------------------------------------------------------------------


@tool
async def get_billing_data(project_id: str, provider: str) -> dict[str, Any]:
    """Retrieve billing/usage data for a project from the source cloud CLI.

    Fetches the most recent billing period data for the given cloud project.
    When a billing client is configured, makes real API calls; otherwise
    returns representative sample data for demonstration.

    Args:
        project_id: The cloud project or account ID.
        provider: Cloud provider identifier ('gcp' or 'aws').

    Returns:
        Dict with 'project_id', 'provider', 'billing_period_days',
        'line_items' (list of billing entries), and 'total_monthly_cost'.
    """
    normalized = provider.strip().lower()
    logger.info("Retrieving billing data for %s/%s", normalized, project_id)

    if _billing_client is not None:
        try:
            result = await _billing_client.get_billing(project_id, normalized)
            if result:
                return result
        except Exception as e:
            logger.warning(
                "Billing client call failed for %s/%s, using fallback: %s",
                normalized,
                project_id,
                e,
            )

    # Fallback to sample data
    line_items = _SAMPLE_BILLING.get(normalized, _SAMPLE_BILLING["gcp"])
    total = round(sum(item["monthly_cost"] for item in line_items), 2)

    return {
        "project_id": project_id,
        "provider": normalized,
        "billing_period_days": 30,
        "line_items": line_items,
        "total_monthly_cost": total,
    }


@tool
async def get_usage_metrics(service_id: str, provider: str, days: int = 30) -> dict[str, Any]:
    """Get usage metrics for a specific service over the last N days.

    Retrieves CPU, memory, network, and uptime metrics for capacity planning.
    Falls back to sample metrics when no real billing client is configured.

    Args:
        service_id: The unique identifier of the service instance.
        provider: Cloud provider identifier ('gcp' or 'aws').
        days: Number of days to look back (default 30).

    Returns:
        Dict with 'service_id', 'provider', 'period_days', and 'metrics'
        containing avg/peak CPU, memory, network, and uptime data.
    """
    normalized = provider.strip().lower()
    logger.info("Retrieving usage metrics for %s/%s over %d days", normalized, service_id, days)

    if _billing_client is not None:
        try:
            result = await _billing_client.get_usage(service_id, normalized, days)
            if result:
                return result
        except Exception as e:
            logger.warning(
                "Usage metrics call failed for %s/%s, using fallback: %s",
                normalized,
                service_id,
                e,
            )

    # Fallback to sample data
    metrics = _SAMPLE_USAGE.get(service_id, {
        "avg_cpu_percent": 30.0,
        "avg_memory_percent": 45.0,
        "peak_cpu_percent": 70.0,
        "network_egress_gb": 50.0,
        "uptime_percent": 99.5,
    })

    return {
        "service_id": service_id,
        "provider": normalized,
        "period_days": days,
        "metrics": metrics,
    }


# ---------------------------------------------------------------------------
# Tool Collection
# ---------------------------------------------------------------------------

billing_tools = [get_billing_data, get_usage_metrics]
