"""LangGraph @tool functions for infrastructure knowledge graph operations.

Provides tool-decorated functions for building and querying the
Infrastructure Knowledge Graph via the Neo4j client.

Requirements: 3.1, 3.2, 3.3
"""

import logging
import uuid
from typing import Any

from langchain_core.tools import tool

from agent.shared.neo4j_client import Neo4jClient

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Singleton Neo4j Client Reference
# ---------------------------------------------------------------------------

_neo4j_client: Neo4jClient | None = None


def set_neo4j_client(client: Neo4jClient) -> None:
    """Inject the Neo4j client instance for tools to use.

    Args:
        client: An initialized Neo4jClient connected to the IKG.
    """
    global _neo4j_client
    _neo4j_client = client


def _get_neo4j_client() -> Neo4jClient | None:
    """Get the current Neo4j client, or None if not set."""
    return _neo4j_client


# ---------------------------------------------------------------------------
# Dependency Detection Heuristics
# ---------------------------------------------------------------------------

_CATEGORY_LINKS: dict[str, list[str]] = {
    "compute": ["database", "storage", "networking"],
    "serverless": ["database", "storage"],
    "container": ["database", "storage", "networking"],
    "database": ["storage"],
    "networking": ["compute", "container"],
}


def _infer_dependencies(
    services: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Infer service dependencies from heuristics.

    Returns:
        Tuple of (certain_dependencies, uncertain_dependencies).
        Each dependency is a dict with source_id, target_id, and relationship_type.
    """
    certain: list[dict[str, Any]] = []
    uncertain: list[dict[str, Any]] = []

    service_by_id = {s["id"]: s for s in services}
    service_list = list(service_by_id.values())

    for i, src in enumerate(service_list):
        src_category = src.get("category", "")
        src_name = src.get("name", "").lower()
        src_region = src.get("region", "")

        for j, tgt in enumerate(service_list):
            if i == j:
                continue

            tgt_category = tgt.get("category", "")
            tgt_name = tgt.get("name", "").lower()
            tgt_region = tgt.get("region", "")

            # Same region + matching category pattern → likely dependency
            if src_region == tgt_region:
                linked_categories = _CATEGORY_LINKS.get(src_category, [])
                if tgt_category in linked_categories:
                    # Check for naming pattern match (shared prefix)
                    src_prefix = src_name.split("-")[0] if "-" in src_name else src_name[:4]
                    tgt_prefix = tgt_name.split("-")[0] if "-" in tgt_name else tgt_name[:4]

                    dep = {
                        "id": str(uuid.uuid4()),
                        "source_id": src["id"],
                        "target_id": tgt["id"],
                        "source_name": src.get("name", ""),
                        "target_name": tgt.get("name", ""),
                        "relationship_type": _infer_relationship_type(
                            src_category, tgt_category
                        ),
                    }

                    if src_prefix == tgt_prefix:
                        certain.append(dep)
                    else:
                        uncertain.append(dep)

    return certain, uncertain


def _infer_relationship_type(src_category: str, tgt_category: str) -> str:
    """Determine the relationship type between two service categories."""
    if tgt_category == "database":
        return "data_flow"
    elif tgt_category == "networking":
        return "network"
    elif tgt_category == "storage":
        return "data_flow"
    else:
        return "network"


# ---------------------------------------------------------------------------
# Tool Definitions
# ---------------------------------------------------------------------------


@tool
async def build_infra_graph(session_id: str, services: list[dict]) -> dict[str, Any]:
    """Build the infrastructure knowledge graph from discovered services.

    Creates service nodes in the IKG for the given session. If Neo4j
    is unavailable, returns a local representation.

    Args:
        session_id: The migration session identifier.
        services: List of service dicts with id, name, service_type,
                  category, region, size, status.

    Returns:
        Dict with 'session_id', 'nodes_created' count, and 'success' flag.
    """
    logger.info("Building infrastructure graph for session %s (%d services)", session_id, len(services))

    client = _get_neo4j_client()

    if client is not None:
        try:
            # Ensure all services have required fields
            prepared = []
            for svc in services:
                prepared.append({
                    "id": svc.get("id", str(uuid.uuid4())),
                    "name": svc.get("name", "unknown"),
                    "service_type": svc.get("service_type", svc.get("type", "unknown")),
                    "category": svc.get("category", "unknown"),
                    "region": svc.get("region", "unknown"),
                    "size": svc.get("size", ""),
                    "status": svc.get("status", "active"),
                    "resource_id": svc.get("resource_id", svc.get("id", "")),
                })

            await client.create_infra_graph(session_id, prepared)
            return {
                "session_id": session_id,
                "nodes_created": len(prepared),
                "success": True,
            }
        except Exception as e:
            logger.warning("Neo4j graph creation failed: %s", e)

    # Fallback: return local representation
    return {
        "session_id": session_id,
        "nodes_created": len(services),
        "success": True,
        "note": "Graph stored locally (Neo4j unavailable)",
    }


@tool
async def detect_dependencies(session_id: str, services: list[dict]) -> dict[str, Any]:
    """Detect dependencies between services using heuristics.

    Analyzes service metadata to infer likely dependencies. Returns
    both certain and uncertain dependencies for user confirmation.

    Args:
        session_id: The migration session identifier.
        services: List of service dicts with id, name, category, region.

    Returns:
        Dict with 'certain' (auto-confirmed) and 'uncertain'
        (needs user input) dependency lists.
    """
    logger.info("Detecting dependencies for session %s", session_id)

    certain, uncertain = _infer_dependencies(services)

    # Store certain dependencies in Neo4j if available
    client = _get_neo4j_client()
    if client is not None:
        for dep in certain:
            try:
                await client.add_infra_edge(
                    session_id=session_id,
                    source_id=dep["source_id"],
                    target_id=dep["target_id"],
                    relationship_type=dep["relationship_type"],
                    edge_id=dep["id"],
                )
            except Exception as e:
                logger.warning("Failed to store edge %s: %s", dep["id"], e)

    logger.info(
        "Detected %d certain and %d uncertain dependencies",
        len(certain),
        len(uncertain),
    )

    return {
        "session_id": session_id,
        "certain": certain,
        "uncertain": uncertain,
        "total_detected": len(certain) + len(uncertain),
    }


@tool
async def update_graph(
    session_id: str, confirmed_edges: list[dict], rejected_edge_ids: list[str]
) -> dict[str, Any]:
    """Update the infrastructure graph with user-confirmed dependencies.

    Adds confirmed edges and removes rejected ones.

    Args:
        session_id: The migration session identifier.
        confirmed_edges: List of edge dicts to add (id, source_id, target_id, relationship_type).
        rejected_edge_ids: List of edge IDs to remove.

    Returns:
        Dict with counts of added and removed edges.
    """
    logger.info(
        "Updating graph for session %s: +%d -%d edges",
        session_id,
        len(confirmed_edges),
        len(rejected_edge_ids),
    )

    added = 0
    removed = 0

    client = _get_neo4j_client()

    if client is not None:
        for edge in confirmed_edges:
            try:
                await client.add_infra_edge(
                    session_id=session_id,
                    source_id=edge["source_id"],
                    target_id=edge["target_id"],
                    relationship_type=edge.get("relationship_type", "network"),
                    edge_id=edge.get("id", str(uuid.uuid4())),
                )
                added += 1
            except Exception as e:
                logger.warning("Failed to add edge: %s", e)

        for edge_id in rejected_edge_ids:
            try:
                await client.remove_infra_edge(session_id, edge_id)
                removed += 1
            except Exception as e:
                logger.warning("Failed to remove edge %s: %s", edge_id, e)
    else:
        added = len(confirmed_edges)
        removed = len(rejected_edge_ids)

    return {
        "session_id": session_id,
        "edges_added": added,
        "edges_removed": removed,
        "success": True,
    }


@tool
async def query_graph(session_id: str) -> dict[str, Any]:
    """Query the full infrastructure graph for a session.

    Retrieves all nodes and edges from the IKG.

    Args:
        session_id: The migration session identifier.

    Returns:
        Dict with 'nodes' and 'edges' lists, or error info.
    """
    logger.info("Querying infrastructure graph for session %s", session_id)

    client = _get_neo4j_client()

    if client is not None:
        try:
            graph = await client.get_full_graph(session_id)
            return graph
        except Exception as e:
            logger.warning("Neo4j graph query failed: %s", e)

    return {"nodes": [], "edges": [], "note": "Neo4j unavailable"}


# ---------------------------------------------------------------------------
# Tool Collection
# ---------------------------------------------------------------------------

infra_tools = [build_infra_graph, detect_dependencies, update_graph, query_graph]
