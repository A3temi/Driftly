"""Project discovery and service identification agent.

Exports the discovery sub-graph, state schema, tools, and system prompt
for use by the orchestrator and other agents.

Requirements: 2.1, 2.2, 2.3, 2.4
"""

from .graph import build_discovery_graph, discovery_subgraph
from .prompts import DISCOVERY_SYSTEM_PROMPT
from .state import DiscoveryState
from .tools import get_service_details, list_projects, scan_services

__all__ = [
    "build_discovery_graph",
    "discovery_subgraph",
    "DiscoveryState",
    "DISCOVERY_SYSTEM_PROMPT",
    "list_projects",
    "scan_services",
    "get_service_details",
]
