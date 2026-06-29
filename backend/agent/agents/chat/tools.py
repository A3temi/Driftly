"""LangGraph @tool functions for the general chat handler.

Provides context-retrieval tools that the chat LLM can use to answer
user questions about their session, services, and migration state.

Requirements: 7.1
"""

import logging
from typing import Any

from langchain_core.tools import tool

from agent.shared.neo4j_client import Neo4jClient

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Singleton client references (injectable for testing)
# ---------------------------------------------------------------------------

_neo4j_client: Neo4jClient | None = None
_session_store: Any = None


def set_neo4j_client(client: Neo4jClient) -> None:
    """Inject the Neo4j client for CKG/IKG queries.

    Args:
        client: An initialized Neo4jClient.
    """
    global _neo4j_client
    _neo4j_client = client


def set_session_store(store: Any) -> None:
    """Inject a session store for retrieving session context.

    Args:
        store: An object with a `get_session(session_id)` method.
    """
    global _session_store
    _session_store = store


# ---------------------------------------------------------------------------
# Tool Definitions
# ---------------------------------------------------------------------------


@tool
async def query_ckg(provider: str, service_name: str) -> dict[str, Any]:
    """Query the Cost Knowledge Graph for service pricing information.

    Retrieves pricing data and equivalency information for a cloud service.

    Args:
        provider: Cloud provider ('gcp', 'aws', or 'alibaba').
        service_name: Name of the service to look up.

    Returns:
        Dict with pricing info or a message if not found.
    """
    client = _neo4j_client

    if client is not None:
        try:
            result = await client.get_service_pricing(provider, service_name)
            if result:
                return {"found": True, "service": service_name, "provider": provider, **result}
        except Exception as e:
            logger.warning("CKG query failed: %s", e)

    return {
        "found": False,
        "service": service_name,
        "provider": provider,
        "message": f"No pricing data found for {provider}/{service_name}.",
    }


@tool
async def query_ikg(session_id: str) -> dict[str, Any]:
    """Query the Infrastructure Knowledge Graph for session dependencies.

    Retrieves the infrastructure graph for the current session.

    Args:
        session_id: The migration session identifier.

    Returns:
        Dict with nodes and edges, or empty graph if unavailable.
    """
    client = _neo4j_client

    if client is not None:
        try:
            graph = await client.get_full_graph(session_id)
            return {
                "found": True,
                "session_id": session_id,
                "node_count": len(graph.get("nodes", [])),
                "edge_count": len(graph.get("edges", [])),
                **graph,
            }
        except Exception as e:
            logger.warning("IKG query failed: %s", e)

    return {
        "found": False,
        "session_id": session_id,
        "nodes": [],
        "edges": [],
        "message": "Infrastructure graph not available.",
    }


@tool
async def get_session_context(session_id: str) -> dict[str, Any]:
    """Get the current session context for answering user questions.

    Retrieves the session state including current phase, discovered
    services, cost report status, and execution progress.

    Args:
        session_id: The migration session identifier.

    Returns:
        Dict with session context information.
    """
    if _session_store is not None:
        try:
            session = await _session_store.get_session(session_id)
            if session:
                return {"found": True, **session}
        except Exception as e:
            logger.warning("Session store query failed: %s", e)

    # Return minimal context
    return {
        "found": False,
        "session_id": session_id,
        "message": "Session context not available. The session may not exist.",
    }


# ---------------------------------------------------------------------------
# Tool Collection
# ---------------------------------------------------------------------------

chat_tools = [query_ckg, query_ikg, get_session_context]
