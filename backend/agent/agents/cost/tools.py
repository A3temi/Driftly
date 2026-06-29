"""LangGraph @tool functions for billing and cost queries.

Provides tool-decorated functions that can be bound to an LLM for
cost-related operations: retrieving billing data, querying the Cost
Knowledge Graph for pricing and equivalency, and computing target costs.

When Neo4j is unavailable, tools gracefully fall back to sample/placeholder
data so the agent can still demonstrate its workflow.

Requirements: 2.1, 2.2, 2.3
"""

import logging
from typing import Any

from langchain_core.tools import tool

from agent.shared.neo4j_client import Neo4jClient

from .calculations import calculate_monthly_cost

logger = logging.getLogger(__name__)

# ─── Sample / Fallback Data ────────────────────────────────────────────────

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
        },
        {
            "service_id": "gcs-bucket-1",
            "service_name": "Cloud Storage",
            "category": "storage",
            "usage": 500.0,
            "unit": "GB",
            "unit_price": 0.026,
            "monthly_cost": 13.00,
        },
        {
            "service_id": "cloudsql-1",
            "service_name": "Cloud SQL",
            "category": "database",
            "usage": 730.0,
            "unit": "hours",
            "unit_price": 0.17,
            "monthly_cost": 124.10,
        },
        {
            "service_id": "cloud-functions-1",
            "service_name": "Cloud Functions",
            "category": "serverless",
            "usage": 2_000_000.0,
            "unit": "invocations",
            "unit_price": 0.0000004,
            "monthly_cost": 0.80,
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
        },
        {
            "service_id": "s3-bucket-1",
            "service_name": "S3",
            "category": "storage",
            "usage": 500.0,
            "unit": "GB",
            "unit_price": 0.023,
            "monthly_cost": 11.50,
        },
        {
            "service_id": "rds-instance-1",
            "service_name": "RDS",
            "category": "database",
            "usage": 730.0,
            "unit": "hours",
            "unit_price": 0.145,
            "monthly_cost": 105.85,
        },
        {
            "service_id": "lambda-1",
            "service_name": "Lambda",
            "category": "serverless",
            "usage": 2_000_000.0,
            "unit": "invocations",
            "unit_price": 0.0000002,
            "monthly_cost": 0.40,
        },
    ],
}

_SAMPLE_EQUIVALENCY: dict[str, dict[str, Any]] = {
    "Compute Engine": {
        "target_service": "ECS",
        "target_provider": "alibaba",
        "compatibility_score": 0.95,
        "unsupported_features": [],
        "notes": "Direct equivalent; similar instance families available.",
    },
    "Cloud Storage": {
        "target_service": "OSS",
        "target_provider": "alibaba",
        "compatibility_score": 0.92,
        "unsupported_features": ["requester_pays"],
        "notes": "Object storage with compatible APIs.",
    },
    "Cloud SQL": {
        "target_service": "ApsaraDB RDS",
        "target_provider": "alibaba",
        "compatibility_score": 0.90,
        "unsupported_features": [],
        "notes": "Managed relational DB; MySQL/PostgreSQL compatible.",
    },
    "Cloud Functions": {
        "target_service": "Function Compute",
        "target_provider": "alibaba",
        "compatibility_score": 0.85,
        "unsupported_features": ["cloud_events_trigger"],
        "notes": "Serverless compute with event-driven architecture.",
    },
    "EC2": {
        "target_service": "ECS",
        "target_provider": "alibaba",
        "compatibility_score": 0.95,
        "unsupported_features": [],
        "notes": "Direct equivalent; similar instance families available.",
    },
    "S3": {
        "target_service": "OSS",
        "target_provider": "alibaba",
        "compatibility_score": 0.93,
        "unsupported_features": [],
        "notes": "Object storage with S3-compatible API layer.",
    },
    "RDS": {
        "target_service": "ApsaraDB RDS",
        "target_provider": "alibaba",
        "compatibility_score": 0.92,
        "unsupported_features": [],
        "notes": "Managed relational DB; engine-compatible.",
    },
    "Lambda": {
        "target_service": "Function Compute",
        "target_provider": "alibaba",
        "compatibility_score": 0.85,
        "unsupported_features": ["lambda_layers"],
        "notes": "Serverless compute; some packaging differences.",
    },
}

_SAMPLE_PRICING: dict[str, dict[str, Any]] = {
    "ECS": {"unit_price": 0.09, "billing_unit": "hours", "region": "cn-hangzhou"},
    "OSS": {"unit_price": 0.02, "billing_unit": "GB", "region": "cn-hangzhou"},
    "ApsaraDB RDS": {
        "unit_price": 0.13,
        "billing_unit": "hours",
        "region": "cn-hangzhou",
    },
    "Function Compute": {
        "unit_price": 0.0000003,
        "billing_unit": "invocations",
        "region": "cn-hangzhou",
    },
}


# ─── Singleton Neo4j Client Reference ──────────────────────────────────────

_neo4j_client: Neo4jClient | None = None


def set_neo4j_client(client: Neo4jClient) -> None:
    """Inject the Neo4j client instance for tools to use.

    Args:
        client: An initialized Neo4jClient connected to the CKG.
    """
    global _neo4j_client
    _neo4j_client = client


def _get_neo4j_client() -> Neo4jClient | None:
    """Get the current Neo4j client, or None if not set."""
    return _neo4j_client


# ─── Tool Definitions ───────────────────────────────────────────────────────


@tool
async def get_billing_data(provider: str, project_id: str) -> list[dict[str, Any]]:
    """Retrieve billing line items for a cloud project.

    Fetches the most recent billing period data for the given provider
    and project. Currently returns sample data; will integrate with real
    billing APIs in the future.

    Args:
        provider: Cloud provider ('gcp' or 'aws').
        project_id: The cloud project or account ID.

    Returns:
        List of billing line item dicts with service_id, service_name,
        category, usage, unit, unit_price, and monthly_cost.
    """
    logger.info("Retrieving billing data for %s/%s", provider, project_id)

    # TODO: Integrate with real billing APIs (GCP Billing Export, AWS Cost Explorer)
    normalized = provider.strip().lower()
    billing = _SAMPLE_BILLING.get(normalized, _SAMPLE_BILLING["gcp"])

    logger.info("Retrieved %d billing line items for %s/%s", len(billing), provider, project_id)
    return billing


@tool
async def query_cost_graph(provider: str, service_name: str) -> dict[str, Any]:
    """Query the Cost Knowledge Graph for service pricing data.

    Attempts to retrieve pricing from Neo4j CKG. Falls back to sample
    pricing data if Neo4j is unavailable.

    Args:
        provider: Cloud provider ('gcp', 'aws', or 'alibaba').
        service_name: Name of the service to look up.

    Returns:
        Dict with pricing info: unit_price, billing_unit, region, and
        optionally pricing_tiers.
    """
    client = _get_neo4j_client()

    if client is not None:
        try:
            result = await client.get_service_pricing(provider, service_name)
            if result:
                logger.info("Retrieved CKG pricing for %s/%s", provider, service_name)
                return result
        except Exception as e:
            logger.warning(
                "Neo4j query failed for %s/%s, using fallback: %s",
                provider,
                service_name,
                e,
            )

    # Fallback to sample pricing
    fallback = _SAMPLE_PRICING.get(service_name, {
        "unit_price": 0.10,
        "billing_unit": "hours",
        "region": "cn-hangzhou",
    })
    logger.info("Using sample pricing for %s/%s", provider, service_name)
    return fallback


@tool
async def query_equivalency(
    source_service: str, source_provider: str
) -> dict[str, Any] | None:
    """Find the Alibaba Cloud equivalent for a source cloud service.

    Queries the Cost Knowledge Graph for equivalency mappings. Falls back
    to built-in sample data if Neo4j is unavailable.

    Args:
        source_service: Name of the source service (e.g., 'Compute Engine').
        source_provider: Source cloud provider ('gcp' or 'aws').

    Returns:
        Dict with target_service, target_provider, compatibility_score,
        unsupported_features, and notes. None if no equivalent found.
    """
    client = _get_neo4j_client()

    if client is not None:
        try:
            result = await client.get_equivalency(source_service, source_provider)
            if result:
                logger.info(
                    "Found CKG equivalency: %s/%s → %s",
                    source_provider,
                    source_service,
                    result.get("target_service", {}).get("name", "unknown"),
                )
                # Normalize Neo4j result to flat dict
                target = result["target_service"]
                return {
                    "target_service": target.get("name", ""),
                    "target_provider": "alibaba",
                    "compatibility_score": result.get("compatibility_score", 0.0),
                    "unsupported_features": result.get("unsupported_features", []),
                    "notes": result.get("notes", ""),
                }
        except Exception as e:
            logger.warning(
                "Neo4j equivalency query failed for %s/%s, using fallback: %s",
                source_provider,
                source_service,
                e,
            )

    # Fallback to sample equivalency
    fallback = _SAMPLE_EQUIVALENCY.get(source_service)
    if fallback:
        logger.info("Using sample equivalency for %s", source_service)
    else:
        logger.info("No equivalency found for %s", source_service)
    return fallback


@tool
async def calculate_target_cost(
    service_name: str, usage: float, pricing: dict
) -> dict[str, Any]:
    """Compute the projected monthly cost on the target platform.

    Uses the pure calculate_monthly_cost function with the given usage
    and pricing information.

    Args:
        service_name: Name of the target service (for labeling).
        usage: Usage quantity matching the billing unit.
        pricing: Dict with at least 'unit_price' key.

    Returns:
        Dict with service_name, usage, unit_price, and projected_monthly_cost.
    """
    unit_price = pricing.get("unit_price", 0.0)
    projected = calculate_monthly_cost(usage, unit_price)

    logger.info(
        "Calculated target cost for %s: %.2f × %.6f = %.2f",
        service_name,
        usage,
        unit_price,
        projected,
    )

    return {
        "service_name": service_name,
        "usage": usage,
        "unit_price": unit_price,
        "projected_monthly_cost": projected,
    }


# ─── Tool Collection ────────────────────────────────────────────────────────

cost_tools = [get_billing_data, query_cost_graph, query_equivalency, calculate_target_cost]
