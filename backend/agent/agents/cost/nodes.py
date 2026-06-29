"""Node functions for the cost analysis sub-graph.

Each function represents a node in the LangGraph sub-graph. Nodes retrieve
billing data, map service equivalencies, calculate projected costs, and
assemble the final cost report.

Requirements: 2.1, 2.2, 2.3, 2.4
"""

import logging
from typing import Any

from langchain_core.messages import AIMessage

from .calculations import build_cost_report, calculate_monthly_cost, calculate_savings
from .state import CostAgentState
from .tools import (
    calculate_target_cost,
    get_billing_data,
    query_cost_graph,
    query_equivalency,
)

logger = logging.getLogger(__name__)


async def get_billing(state: CostAgentState) -> dict[str, Any]:
    """Retrieve billing data from the source cloud provider.

    Calls the get_billing_data tool and stores line items in state.

    Args:
        state: The current cost agent state.

    Returns:
        State update with billing_data and optionally error.
    """
    provider = state["provider"]
    project_id = state["project_id"]

    logger.info("Fetching billing data for %s/%s", provider, project_id)

    try:
        result = await get_billing_data.ainvoke(
            {"provider": provider, "project_id": project_id}
        )
        line_items = result.get("line_items", result) if isinstance(result, dict) else result

        logger.info("Retrieved %d billing line items", len(line_items))
        return {"billing_data": line_items}

    except Exception as e:
        logger.error("Failed to retrieve billing data: %s", e)
        return {"billing_data": [], "error": f"Billing retrieval failed: {e}"}


async def map_equivalencies(state: CostAgentState) -> dict[str, Any]:
    """Map each billed service to its Alibaba Cloud equivalent.

    Queries the Cost Knowledge Graph for equivalency data for each
    service in the billing data.

    Args:
        state: The current cost agent state.

    Returns:
        State update with equivalency_map and unmapped_services.
    """
    billing_data = state.get("billing_data", [])
    provider = state["provider"]

    equivalency_map: dict[str, dict[str, Any]] = {}
    unmapped: list[str] = []

    for item in billing_data:
        service_name = item.get("service_name", "")
        if not service_name:
            continue

        try:
            equiv = await query_equivalency.ainvoke(
                {"source_service": service_name, "source_provider": provider}
            )
            if equiv:
                equivalency_map[service_name] = equiv
            else:
                unmapped.append(service_name)
        except Exception as e:
            logger.warning("Equivalency lookup failed for %s: %s", service_name, e)
            unmapped.append(service_name)

    logger.info(
        "Equivalency mapping: %d mapped, %d unmapped",
        len(equivalency_map),
        len(unmapped),
    )
    return {"equivalency_map": equivalency_map, "unmapped_services": unmapped}


async def calculate_costs(state: CostAgentState) -> dict[str, Any]:
    """Calculate projected costs for all mapped services.

    For each mapped service, retrieves Alibaba pricing and computes
    the projected monthly cost based on current usage.

    Args:
        state: The current cost agent state.

    Returns:
        State update with cost_comparisons list.
    """
    billing_data = state.get("billing_data", [])
    equivalency_map = state.get("equivalency_map", {})

    comparisons: list[dict[str, Any]] = []

    for item in billing_data:
        service_name = item.get("service_name", "")
        service_id = item.get("service_id", "")
        current_cost = item.get("monthly_cost", 0.0)
        usage = item.get("usage", 0.0)

        equiv = equivalency_map.get(service_name)
        if not equiv:
            # Unmapped — include with zero projected cost
            comparisons.append({
                "service_id": service_id,
                "source_service": service_name,
                "target_service": "N/A",
                "current_monthly_cost": current_cost,
                "projected_monthly_cost": 0.0,
                "savings_amount": 0.0,
                "savings_percent": 0.0,
                "is_mapped": False,
            })
            continue

        target_service = equiv.get("target_service", "")

        # Get target pricing
        try:
            pricing = await query_cost_graph.ainvoke(
                {"provider": "alibaba", "service_name": target_service}
            )
        except Exception as e:
            logger.warning("Pricing lookup failed for %s: %s", target_service, e)
            pricing = {"unit_price": 0.0}

        # Calculate projected cost
        unit_price = pricing.get("unit_price", 0.0)
        projected_cost = calculate_monthly_cost(usage, unit_price)
        savings_amount, savings_percent = calculate_savings(current_cost, projected_cost)

        comparisons.append({
            "service_id": service_id,
            "source_service": service_name,
            "target_service": target_service,
            "current_monthly_cost": current_cost,
            "projected_monthly_cost": projected_cost,
            "savings_amount": savings_amount,
            "savings_percent": savings_percent,
            "is_mapped": True,
            "compatibility_score": equiv.get("compatibility_score", 0.0),
            "unsupported_features": equiv.get("unsupported_features", []),
        })

    logger.info("Calculated costs for %d services", len(comparisons))
    return {"cost_comparisons": comparisons}


async def present_report(state: CostAgentState) -> dict[str, Any]:
    """Assemble and present the final cost report.

    Builds the cost report from comparisons and unmapped services,
    then generates a user-facing summary message.

    Args:
        state: The current cost agent state.

    Returns:
        State update with cost_report and a summary AIMessage.
    """
    comparisons = state.get("cost_comparisons", [])
    unmapped = state.get("unmapped_services", [])

    report = build_cost_report(comparisons, unmapped)

    # Build user-facing summary
    lines: list[str] = ["## Cost Analysis Report\n"]
    lines.append(
        f"**Current monthly cost:** ${report['total_current']:.2f}\n"
        f"**Projected monthly cost (Alibaba Cloud):** ${report['total_projected']:.2f}\n"
        f"**Estimated savings:** ${report['total_savings']:.2f} "
        f"({report['total_savings_percent']:.1f}%)\n"
    )

    # Per-service breakdown
    mapped_services = [s for s in report["per_service"] if s.get("is_mapped")]
    if mapped_services:
        lines.append("### Per-Service Breakdown\n")
        lines.append("| Source | Target | Current | Projected | Savings |")
        lines.append("|--------|--------|---------|-----------|---------|")
        for svc in mapped_services:
            lines.append(
                f"| {svc['source_service']} | {svc['target_service']} "
                f"| ${svc['current_monthly_cost']:.2f} "
                f"| ${svc['projected_monthly_cost']:.2f} "
                f"| ${svc['savings_amount']:.2f} ({svc['savings_percent']:.1f}%) |"
            )

    if unmapped:
        lines.append(f"\n### Unmapped Services ({len(unmapped)})")
        lines.append("These services have no direct Alibaba Cloud equivalent:")
        for svc_name in unmapped:
            lines.append(f"- {svc_name}")

    lines.append("\n*Note: Costs are estimates based on current usage patterns.*")

    message = AIMessage(content="\n".join(lines))

    return {"cost_report": report, "messages": [message]}
