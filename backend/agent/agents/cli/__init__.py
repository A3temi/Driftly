"""CLI authentication and connection verification sub-agent.

Exports the compiled CLI sub-graph that handles:
- Source and target CLI installation checks
- Authentication verification for both providers
- Status reporting with actionable remediation steps

Usage:
    from agent.agents.cli import cli_subgraph

    result = await cli_subgraph.ainvoke({
        "messages": [],
        "provider": "gcp",
        "target_provider": "alibaba",
        "source_cli_installed": False,
        "source_cli_authenticated": False,
        "source_identity": "",
        "target_cli_installed": False,
        "target_cli_authenticated": False,
        "target_identity": "",
        "error": None,
    })
"""

from .graph import build_cli_graph, cli_subgraph
from .state import CLIAgentState

__all__ = ["cli_subgraph", "build_cli_graph", "CLIAgentState"]
