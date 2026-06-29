"""Pure cost calculation functions for the cost analysis agent.

All functions in this module are pure (no I/O, no external dependencies)
and fully testable without mocks or fixtures.

Requirements: 2.2, 2.3, 2.4
"""


def calculate_monthly_cost(usage: float, unit_price: float) -> float:
    """Calculate monthly cost rounded to 2 decimal places.

    Args:
        usage: The usage quantity (e.g., hours, GB, requests).
        unit_price: Price per unit of usage.

    Returns:
        The total cost rounded to 2 decimal places.

    Examples:
        >>> calculate_monthly_cost(730, 0.12)
        87.6
        >>> calculate_monthly_cost(100, 0.023)
        2.3
        >>> calculate_monthly_cost(0, 5.0)
        0.0
    """
    return round(usage * unit_price, 2)


def calculate_savings(current: float, projected: float) -> tuple[float, float]:
    """Calculate savings amount and percentage between current and projected cost.

    Args:
        current: The current monthly cost.
        projected: The projected monthly cost on target platform.

    Returns:
        A tuple of (savings_amount, savings_percent), both rounded to 2 decimals.
        A positive savings_amount means the projected cost is lower (saving money).
        savings_percent is relative to the current cost; returns 0.0 if current is 0.

    Examples:
        >>> calculate_savings(100.0, 75.0)
        (25.0, 25.0)
        >>> calculate_savings(50.0, 60.0)
        (-10.0, -20.0)
        >>> calculate_savings(0.0, 10.0)
        (-10.0, 0.0)
    """
    savings_amount = round(current - projected, 2)

    if current == 0:
        savings_percent = 0.0
    else:
        savings_percent = round((savings_amount / current) * 100, 2)

    return savings_amount, savings_percent


def build_cost_report(comparisons: list[dict], unmapped: list[str]) -> dict:
    """Build a CostReport dict from per-service comparisons and unmapped services.

    Aggregates totals from mapped services only. Unmapped services are listed
    separately and excluded from savings calculations.

    Args:
        comparisons: List of per-service comparison dicts. Each must contain:
            - service_id: str
            - source_service: str
            - target_service: str
            - current_monthly_cost: float
            - projected_monthly_cost: float
            - savings_amount: float
            - savings_percent: float
            - is_mapped: bool (True for successfully mapped services)
        unmapped: List of service names that have no Alibaba equivalent.

    Returns:
        A dict matching the CostReport model structure:
            - total_current: sum of current costs (mapped only)
            - total_projected: sum of projected costs (mapped only)
            - total_savings: sum of savings amounts (mapped only)
            - total_savings_percent: overall savings percent (mapped only)
            - per_service: comparisons sorted by savings_amount descending
            - unmapped_services: list of unmapped service names
            - currency: "USD"
            - billing_period_days: 30

    Examples:
        >>> build_cost_report([], [])
        {'total_current': 0.0, 'total_projected': 0.0, 'total_savings': 0.0, \
'total_savings_percent': 0.0, 'per_service': [], 'unmapped_services': [], \
'currency': 'USD', 'billing_period_days': 30}
    """
    # Filter to mapped comparisons for totals
    mapped = [c for c in comparisons if c.get("is_mapped", True)]

    total_current = round(sum(c["current_monthly_cost"] for c in mapped), 2)
    total_projected = round(sum(c["projected_monthly_cost"] for c in mapped), 2)
    total_savings = round(sum(c["savings_amount"] for c in mapped), 2)

    if total_current > 0:
        total_savings_percent = round((total_savings / total_current) * 100, 2)
    else:
        total_savings_percent = 0.0

    # Sort per_service by savings_amount descending (biggest savings first)
    sorted_comparisons = sorted(
        comparisons, key=lambda c: c.get("savings_amount", 0), reverse=True
    )

    return {
        "total_current": total_current,
        "total_projected": total_projected,
        "total_savings": total_savings,
        "total_savings_percent": total_savings_percent,
        "per_service": sorted_comparisons,
        "unmapped_services": unmapped,
        "currency": "USD",
        "billing_period_days": 30,
    }
