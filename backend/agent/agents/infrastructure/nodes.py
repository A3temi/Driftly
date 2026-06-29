"""Node functions for the infrastructure knowledge graph sub-graph.

Each function represents a node in the LangGraph sub-graph. Nodes build
the graph, detect dependencies, and handle disambiguation with the user.

Requirements: 3.1, 3.2, 3.3
"""

import logging
from typing import Any

from langchain_core.messages import AIMessage

from .state import InfraAgentState
from .tools import build_infra_graph, detect_dependencies, query_graph, update_graph

logger = logging.getLogger(__name__)


async def build_graph(state: InfraAgentState) -> dict[str, Any]:
    """Build the infrastructure knowledge graph from discovered services.

    Creates service nodes for all discovered services in this session.

    Args:
        state: The current infrastructure agent state.

    Returns:
        State update with graph_built flag.
    """
    session_id = state["session_id"]
    services = state.get("services", [])

    if not services:
        return {
            "graph_built": False,
            "error": "No services provided to build infrastructure graph.",
        }

    logger.info("Building IKG for session %s with %d services", session_id, len(services))

    try:
        result = await build_infra_graph.ainvoke(
            {"session_id": session_id, "services": services}
        )
        return {
            "graph_built": result.get("success", False),
            "messages": [AIMessage(content=(
                f"Infrastructure graph created with {result.get('nodes_created', 0)} "
                f"service nodes. Now detecting dependencies..."
            ))],
        }
    except Exception as e:
        logger.error("Failed to build infrastructure graph: %s", e)
        return {
            "graph_built": False,
            "error": f"Graph construction failed: {e}",
        }


async def detect_deps(state: InfraAgentState) -> dict[str, Any]:
    """Detect dependencies between services using heuristics.

    Identifies certain and uncertain dependencies and stores
    them in state for disambiguation.

    Args:
        state: The current infrastructure agent state.

    Returns:
        State update with detected_dependencies, confirmed_dependencies,
        and uncertain_dependencies.
    """
    session_id = state["session_id"]
    services = state.get("services", [])

    logger.info("Detecting dependencies for session %s", session_id)

    try:
        result = await detect_dependencies.ainvoke(
            {"session_id": session_id, "services": services}
        )

        certain = result.get("certain", [])
        uncertain = result.get("uncertain", [])

        return {
            "detected_dependencies": certain + uncertain,
            "confirmed_dependencies": certain,
            "uncertain_dependencies": uncertain,
        }
    except Exception as e:
        logger.error("Dependency detection failed: %s", e)
        return {
            "detected_dependencies": [],
            "confirmed_dependencies": [],
            "uncertain_dependencies": [],
            "error": f"Dependency detection failed: {e}",
        }


async def disambiguate(state: InfraAgentState) -> dict[str, Any]:
    """Present uncertain dependencies to the user for confirmation.

    Generates a message asking the user to confirm or reject
    ambiguous dependencies. If there are no uncertain dependencies,
    proceeds directly.

    Args:
        state: The current infrastructure agent state.

    Returns:
        State update with a disambiguation message for the user.
    """
    uncertain = state.get("uncertain_dependencies", [])
    confirmed = state.get("confirmed_dependencies", [])

    if not uncertain:
        # No disambiguation needed
        lines = ["## Infrastructure Graph Complete\n"]
        lines.append(f"Detected {len(confirmed)} dependencies (all confirmed).")
        lines.append("\nThe infrastructure graph is ready for migration planning.")
        return {"messages": [AIMessage(content="\n".join(lines))]}

    # Build disambiguation message
    lines = ["## Dependency Confirmation Needed\n"]
    lines.append(
        f"I detected {len(uncertain)} possible dependencies that I'm not "
        f"certain about. Please confirm or reject each:\n"
    )

    for i, dep in enumerate(uncertain, 1):
        src_name = dep.get("source_name", dep.get("source_id", "?"))
        tgt_name = dep.get("target_name", dep.get("target_id", "?"))
        rel_type = dep.get("relationship_type", "unknown")
        lines.append(f"{i}. **{src_name}** → **{tgt_name}** ({rel_type})")

    lines.append("\nPlease reply with the numbers you'd like to confirm, ")
    lines.append("or say 'confirm all' / 'reject all'.")

    return {"messages": [AIMessage(content="\n".join(lines))]}


async def finalize_graph(state: InfraAgentState) -> dict[str, Any]:
    """Finalize the graph by storing confirmed edges and querying the result.

    Updates the IKG with user-confirmed edges, removes rejected ones,
    and retrieves the final graph structure.

    Args:
        state: The current infrastructure agent state.

    Returns:
        State update with final graph_data and summary message.
    """
    session_id = state["session_id"]
    confirmed = state.get("confirmed_dependencies", [])
    rejected = state.get("rejected_dependencies", [])

    # Update graph with confirmed/rejected edges
    rejected_ids = [dep.get("id", "") for dep in rejected if dep.get("id")]

    if confirmed or rejected_ids:
        try:
            await update_graph.ainvoke({
                "session_id": session_id,
                "confirmed_edges": confirmed,
                "rejected_edge_ids": rejected_ids,
            })
        except Exception as e:
            logger.warning("Graph update partially failed: %s", e)

    # Query final graph
    try:
        graph_data = await query_graph.ainvoke({"session_id": session_id})
    except Exception as e:
        logger.warning("Final graph query failed: %s", e)
        graph_data = {"nodes": [], "edges": []}

    # Build summary
    nodes = graph_data.get("nodes", [])
    edges = graph_data.get("edges", [])

    lines = ["## Infrastructure Graph Finalized\n"]
    lines.append(f"**Nodes:** {len(nodes)} services")
    lines.append(f"**Edges:** {len(edges)} dependencies\n")

    if edges:
        lines.append("### Dependencies")
        for edge in edges:
            src_id = edge.get("source_id", "?")
            tgt_id = edge.get("target_id", "?")
            rel = edge.get("relationship_type", "unknown")
            lines.append(f"- {src_id} → {tgt_id} ({rel})")

    lines.append("\nThe infrastructure graph is ready for migration planning.")

    return {
        "graph_data": graph_data,
        "messages": [AIMessage(content="\n".join(lines))],
    }
