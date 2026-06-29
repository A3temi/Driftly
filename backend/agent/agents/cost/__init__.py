"""Cost analysis and comparison agent.

Provides pure cost calculation functions, LangGraph @tool wrappers for
billing/cost queries against the Cost Knowledge Graph, and a sub-graph
that orchestrates the full cost comparison workflow:

    get_billing → map_equivalencies → calculate_costs → present_report → END

Requirements: 2.1, 2.2, 2.3, 2.4
"""

from .calculations import build_cost_report, calculate_monthly_cost, calculate_savings
from .graph import build_cost_graph, cost_subgraph
from .nodes import calculate_costs, get_billing, map_equivalencies, present_report
from .state import CostAgentState

__all__ = [
    "CostAgentState",
    "build_cost_graph",
    "build_cost_report",
    "calculate_costs",
    "calculate_monthly_cost",
    "calculate_savings",
    "cost_subgraph",
    "get_billing",
    "map_equivalencies",
    "present_report",
]
