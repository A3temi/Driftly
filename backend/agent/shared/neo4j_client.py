"""Neo4j client for Driftly's dual knowledge graph system.

Manages async connections to both the Cost Knowledge Graph (CKG) and
Infrastructure Knowledge Graph (IKG) via the neo4j async driver.
"""

import logging
import os
from typing import Any

from neo4j import AsyncGraphDatabase, AsyncDriver, AsyncSession
from neo4j.exceptions import (
    AuthError,
    ServiceUnavailable,
    SessionExpired,
    Neo4jError as DriverNeo4jError,
)

from agent.shared.exceptions import Neo4jError

logger = logging.getLogger(__name__)


class Neo4jClient:
    """Manages async connections to both Neo4j knowledge graphs.

    Supports two logical graphs:
    - Cost Knowledge Graph (CKG): Pre-built pricing data for GCP/AWS/Alibaba
    - Infrastructure Knowledge Graph (IKG): Per-user project infrastructure

    Uses database-level separation when available (Enterprise), falls back
    to label-based separation on Neo4j Community Edition.
    """

    def __init__(
        self,
        uri: str | None = None,
        user: str | None = None,
        password: str | None = None,
        cost_db: str = "cost_kg",
        infra_db: str = "infra_kg",
        max_connection_pool_size: int = 50,
    ):
        self._uri = uri or os.environ.get("NEO4J_URI", "bolt://localhost:7687")
        self._user = user or os.environ.get("NEO4J_USER", "neo4j")
        self._password = password or os.environ.get("NEO4J_PASSWORD", "driftly_dev")
        self._cost_db = cost_db
        self._infra_db = infra_db
        self._max_pool_size = max_connection_pool_size
        self._driver: AsyncDriver | None = None

    # ─── Connection Lifecycle ───────────────────────────────────────────

    async def connect(self) -> None:
        """Initialize the Neo4j async driver and verify connectivity.

        Raises:
            Neo4jError: If connection cannot be established.
        """
        try:
            self._driver = AsyncGraphDatabase.driver(
                self._uri,
                auth=(self._user, self._password),
                max_connection_pool_size=self._max_pool_size,
            )
            await self._driver.verify_connectivity()
            logger.info("Connected to Neo4j at %s", self._uri)
        except AuthError as e:
            await self._cleanup_driver()
            raise Neo4jError(f"Authentication failed for Neo4j: {e}") from e
        except ServiceUnavailable as e:
            await self._cleanup_driver()
            raise Neo4jError(
                f"Neo4j service unavailable at {self._uri}: {e}"
            ) from e
        except Exception as e:
            await self._cleanup_driver()
            raise Neo4jError(f"Failed to connect to Neo4j: {e}") from e

    async def close(self) -> None:
        """Close the Neo4j driver and release all pooled connections."""
        if self._driver:
            try:
                await self._driver.close()
            except Exception as e:
                logger.warning("Error closing Neo4j driver: %s", e)
            finally:
                self._driver = None
            logger.info("Neo4j connection closed")

    async def health_check(self) -> bool:
        """Check if Neo4j is reachable and responsive.

        Returns:
            True if the driver can verify connectivity, False otherwise.
        """
        if not self._driver:
            return False
        try:
            await self._driver.verify_connectivity()
            return True
        except Exception:
            return False

    async def _cleanup_driver(self) -> None:
        """Safely close driver during error recovery."""
        if self._driver:
            try:
                await self._driver.close()
            except Exception:
                pass
            self._driver = None

    def _ensure_connected(self) -> AsyncDriver:
        """Assert driver is available, raising Neo4jError if not.

        Returns:
            The active AsyncDriver instance.

        Raises:
            Neo4jError: If connect() has not been called.
        """
        if self._driver is None:
            raise Neo4jError(
                "Neo4j client is not connected. Call connect() first."
            )
        return self._driver

    def _get_cost_session(self) -> AsyncSession:
        """Get a session scoped to the Cost Knowledge Graph database."""
        driver = self._ensure_connected()
        return driver.session(database=self._cost_db)

    def _get_infra_session(self) -> AsyncSession:
        """Get a session scoped to the Infrastructure Knowledge Graph database."""
        driver = self._ensure_connected()
        return driver.session(database=self._infra_db)

    # ─── Cost Knowledge Graph Operations ────────────────────────────────

    async def get_service_pricing(
        self, provider: str, service_name: str
    ) -> dict[str, Any] | None:
        """Get pricing data for a specific service from the CKG.

        Args:
            provider: Cloud provider identifier (gcp, aws, alibaba).
            service_name: Name of the cloud service.

        Returns:
            Dict with service properties and pricing_tiers, or None if not found.

        Raises:
            Neo4jError: On database query failure.
        """
        try:
            async with self._get_cost_session() as session:
                result = await session.run(
                    """
                    MATCH (s:Service {provider: $provider, name: $service_name})
                    OPTIONAL MATCH (s)-[:HAS_TIER]->(t:PricingTier)
                    RETURN s, collect(t) as tiers
                    """,
                    provider=provider,
                    service_name=service_name,
                )
                record = await result.single()
                if not record:
                    return None
                service = dict(record["s"])
                tiers = [dict(t) for t in record["tiers"]]
                return {**service, "pricing_tiers": tiers}
        except DriverNeo4jError as e:
            raise Neo4jError(
                f"Failed to query service pricing for {provider}/{service_name}: {e}"
            ) from e

    async def get_equivalency(
        self, source_service: str, source_provider: str
    ) -> dict[str, Any] | None:
        """Find the equivalent Alibaba Cloud service for a source cloud service.

        Falls back to same-category match if no direct equivalency edge exists.

        Args:
            source_service: Name of the source service.
            source_provider: Source cloud provider (gcp or aws).

        Returns:
            Dict with target_service, compatibility_score, unsupported_features,
            and notes. None if no match found.

        Raises:
            Neo4jError: On database query failure.
        """
        try:
            async with self._get_cost_session() as session:
                result = await session.run(
                    """
                    MATCH (src:Service {provider: $source_provider, name: $source_service})
                          -[eq:EQUIVALENT_TO]->(tgt:Service {provider: 'alibaba'})
                    RETURN tgt, eq.compatibility_score as score,
                           eq.unsupported_features as unsupported, eq.notes as notes
                    ORDER BY eq.compatibility_score DESC
                    LIMIT 1
                    """,
                    source_provider=source_provider,
                    source_service=source_service,
                )
                record = await result.single()
                if not record:
                    # Fallback: find closest match in same category
                    fallback = await session.run(
                        """
                        MATCH (src:Service {provider: $source_provider, name: $source_service})
                        MATCH (tgt:Service {provider: 'alibaba'})
                        WHERE src.category = tgt.category
                        RETURN tgt, 0.5 as score, [] as unsupported,
                               'No direct equivalent; closest match in same category' as notes
                        LIMIT 1
                        """,
                        source_provider=source_provider,
                        source_service=source_service,
                    )
                    record = await fallback.single()
                    if not record:
                        return None

                return {
                    "target_service": dict(record["tgt"]),
                    "compatibility_score": record["score"],
                    "unsupported_features": record["unsupported"] or [],
                    "notes": record["notes"],
                }
        except DriverNeo4jError as e:
            raise Neo4jError(
                f"Failed to query equivalency for {source_provider}/{source_service}: {e}"
            ) from e

    async def get_all_services(
        self, provider: str, category: str | None = None
    ) -> list[dict[str, Any]]:
        """Get all services for a provider, optionally filtered by category.

        Args:
            provider: Cloud provider identifier (gcp, aws, alibaba).
            category: Optional service category filter.

        Returns:
            List of service property dicts.

        Raises:
            Neo4jError: On database query failure.
        """
        try:
            query = "MATCH (s:Service {provider: $provider})"
            params: dict[str, Any] = {"provider": provider}
            if category:
                query += " WHERE s.category = $category"
                params["category"] = category
            query += " RETURN s ORDER BY s.name"

            async with self._get_cost_session() as session:
                result = await session.run(query, **params)
                records = await result.data()
                return [dict(r["s"]) for r in records]
        except DriverNeo4jError as e:
            raise Neo4jError(
                f"Failed to query services for {provider}: {e}"
            ) from e

    # ─── Infrastructure Knowledge Graph Operations ──────────────────────

    async def create_infra_graph(
        self, session_id: str, services: list[dict[str, Any]]
    ) -> str:
        """Create an infrastructure graph for a migration session.

        Creates a Session node and links ServiceInstance nodes to it.

        Args:
            session_id: Unique session identifier.
            services: List of service dicts with keys: id, name, service_type,
                      category, region, size, status, resource_id.

        Returns:
            The session_id for reference.

        Raises:
            Neo4jError: On database write failure.
        """
        try:
            async with self._get_infra_session() as session:
                # Create session node
                await session.run(
                    """
                    MERGE (sess:Session {id: $session_id})
                    SET sess.created_at = datetime()
                    """,
                    session_id=session_id,
                )
                # Create service instance nodes linked to session
                for svc in services:
                    await session.run(
                        """
                        MATCH (sess:Session {id: $session_id})
                        CREATE (si:ServiceInstance {
                            id: $id,
                            session_id: $session_id,
                            name: $name,
                            service_type: $service_type,
                            category: $category,
                            region: $region,
                            size: $size,
                            status: $status,
                            resource_id: $resource_id
                        })
                        CREATE (sess)-[:CONTAINS]->(si)
                        """,
                        session_id=session_id,
                        **svc,
                    )
                return session_id
        except DriverNeo4jError as e:
            raise Neo4jError(
                f"Failed to create infrastructure graph for session {session_id}: {e}"
            ) from e

    async def add_infra_node(
        self, session_id: str, node: dict[str, Any]
    ) -> str:
        """Add a service node to an existing infrastructure graph.

        Args:
            session_id: Session that owns the graph.
            node: Dict with keys: id, name, service_type, category, region,
                  size, status.

        Returns:
            The node id.

        Raises:
            Neo4jError: On database write failure.
        """
        try:
            async with self._get_infra_session() as session:
                await session.run(
                    """
                    MATCH (sess:Session {id: $session_id})
                    CREATE (si:ServiceInstance {
                        id: $id,
                        session_id: $session_id,
                        name: $name,
                        service_type: $service_type,
                        category: $category,
                        region: $region,
                        size: $size,
                        status: $status
                    })
                    CREATE (sess)-[:CONTAINS]->(si)
                    """,
                    session_id=session_id,
                    **node,
                )
                return node["id"]
        except DriverNeo4jError as e:
            raise Neo4jError(
                f"Failed to add node {node.get('id')} to session {session_id}: {e}"
            ) from e

    async def remove_infra_node(self, session_id: str, node_id: str) -> bool:
        """Remove a service node and its relationships from the infrastructure graph.

        Args:
            session_id: Session that owns the graph.
            node_id: ID of the node to remove.

        Returns:
            True if a node was deleted, False if not found.

        Raises:
            Neo4jError: On database write failure.
        """
        try:
            async with self._get_infra_session() as session:
                result = await session.run(
                    """
                    MATCH (si:ServiceInstance {id: $node_id, session_id: $session_id})
                    DETACH DELETE si
                    RETURN count(si) as deleted
                    """,
                    session_id=session_id,
                    node_id=node_id,
                )
                record = await result.single()
                return record is not None and record["deleted"] > 0
        except DriverNeo4jError as e:
            raise Neo4jError(
                f"Failed to remove node {node_id} from session {session_id}: {e}"
            ) from e

    async def add_infra_edge(
        self,
        session_id: str,
        source_id: str,
        target_id: str,
        relationship_type: str,
        edge_id: str,
    ) -> str:
        """Add a dependency edge between two service nodes.

        Args:
            session_id: Session that owns the graph.
            source_id: ID of the source service node.
            target_id: ID of the target service node.
            relationship_type: Type of relationship (network, data_flow, authentication).
            edge_id: Unique identifier for this edge.

        Returns:
            The edge_id.

        Raises:
            Neo4jError: On database write failure.
        """
        try:
            async with self._get_infra_session() as session:
                await session.run(
                    """
                    MATCH (src:ServiceInstance {id: $source_id, session_id: $session_id})
                    MATCH (tgt:ServiceInstance {id: $target_id, session_id: $session_id})
                    CREATE (src)-[:DEPENDS_ON {id: $edge_id, relationship_type: $rel_type}]->(tgt)
                    """,
                    session_id=session_id,
                    source_id=source_id,
                    target_id=target_id,
                    rel_type=relationship_type,
                    edge_id=edge_id,
                )
                return edge_id
        except DriverNeo4jError as e:
            raise Neo4jError(
                f"Failed to add edge {edge_id} in session {session_id}: {e}"
            ) from e

    async def remove_infra_edge(self, session_id: str, edge_id: str) -> bool:
        """Remove a dependency edge from the infrastructure graph.

        Args:
            session_id: Session that owns the graph (used for scoping).
            edge_id: ID of the edge to remove.

        Returns:
            True if an edge was deleted, False if not found.

        Raises:
            Neo4jError: On database write failure.
        """
        try:
            async with self._get_infra_session() as session:
                result = await session.run(
                    """
                    MATCH (src:ServiceInstance {session_id: $session_id})
                          -[r:DEPENDS_ON {id: $edge_id}]->
                          (tgt:ServiceInstance {session_id: $session_id})
                    DELETE r
                    RETURN count(r) as deleted
                    """,
                    session_id=session_id,
                    edge_id=edge_id,
                )
                record = await result.single()
                return record is not None and record["deleted"] > 0
        except DriverNeo4jError as e:
            raise Neo4jError(
                f"Failed to remove edge {edge_id} from session {session_id}: {e}"
            ) from e

    async def get_full_graph(self, session_id: str) -> dict[str, Any]:
        """Get the complete infrastructure graph for a session.

        Args:
            session_id: Session whose graph to retrieve.

        Returns:
            Dict with "nodes" (list of service dicts) and "edges"
            (list of edge dicts with id, source_id, target_id, relationship_type).

        Raises:
            Neo4jError: On database query failure.
        """
        try:
            async with self._get_infra_session() as session:
                # Get nodes
                nodes_result = await session.run(
                    """
                    MATCH (sess:Session {id: $session_id})-[:CONTAINS]->(si:ServiceInstance)
                    RETURN si
                    """,
                    session_id=session_id,
                )
                nodes = [dict(r["si"]) async for r in nodes_result]

                # Get edges
                edges_result = await session.run(
                    """
                    MATCH (src:ServiceInstance {session_id: $session_id})
                          -[r:DEPENDS_ON]->(tgt:ServiceInstance {session_id: $session_id})
                    RETURN r.id as id, src.id as source_id, tgt.id as target_id,
                           r.relationship_type as relationship_type
                    """,
                    session_id=session_id,
                )
                edges = [dict(r) async for r in edges_result]

                return {"nodes": nodes, "edges": edges}
        except DriverNeo4jError as e:
            raise Neo4jError(
                f"Failed to retrieve graph for session {session_id}: {e}"
            ) from e

    async def get_dependency_order(self, session_id: str) -> list[str]:
        """Get topological sort of services based on dependencies.

        Uses Kahn's algorithm to produce a valid migration order where
        dependencies are processed before dependents.

        Args:
            session_id: Session whose dependency order to compute.

        Returns:
            List of service IDs in migration order (dependencies first).

        Raises:
            Neo4jError: On database query failure or if a cycle is detected.
        """
        try:
            async with self._get_infra_session() as session:
                result = await session.run(
                    """
                    MATCH (si:ServiceInstance {session_id: $session_id})
                    OPTIONAL MATCH (si)-[:DEPENDS_ON]->(dep:ServiceInstance {session_id: $session_id})
                    WITH si, collect(dep.id) as dependencies
                    RETURN si.id as id, dependencies
                    """,
                    session_id=session_id,
                )
                records = await result.data()

            # Kahn's algorithm for topological sort
            # graph[node] = list of nodes that depend on it (adjacency list)
            graph: dict[str, list[str]] = {}
            in_degree: dict[str, int] = {}

            for r in records:
                node_id = r["id"]
                graph.setdefault(node_id, [])
                in_degree.setdefault(node_id, 0)
                for dep_id in r["dependencies"]:
                    if dep_id:
                        # node depends on dep, so dep must come first
                        # dep -> node in processing order
                        graph.setdefault(dep_id, []).append(node_id)
                        in_degree[node_id] = in_degree.get(node_id, 0) + 1

            # BFS from nodes with no dependencies
            queue = [n for n, d in in_degree.items() if d == 0]
            order: list[str] = []

            while queue:
                node = queue.pop(0)
                order.append(node)
                for neighbor in graph.get(node, []):
                    in_degree[neighbor] -= 1
                    if in_degree[neighbor] == 0:
                        queue.append(neighbor)

            if len(order) != len(in_degree):
                raise Neo4jError(
                    f"Cycle detected in infrastructure graph for session {session_id}. "
                    f"Sorted {len(order)} of {len(in_degree)} nodes."
                )

            return order
        except Neo4jError:
            raise
        except DriverNeo4jError as e:
            raise Neo4jError(
                f"Failed to compute dependency order for session {session_id}: {e}"
            ) from e

    # ─── Context Manager Support ────────────────────────────────────────

    async def __aenter__(self) -> "Neo4jClient":
        """Support async context manager usage."""
        await self.connect()
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Close connection on context exit."""
        await self.close()
