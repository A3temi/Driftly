"""Infrastructure graph visualization routes.

Provides endpoints for retrieving and modifying the Infrastructure
Knowledge Graph (IKG) for a given migration session.
"""

from fastapi import APIRouter, Response
from pydantic import BaseModel, Field

from agent.shared.models import (
    DependencyEdge,
    RelationshipType,
    ServiceCategory,
    ServiceNode,
    ServiceStatus,
)
from api.dependencies import Neo4jDep, SessionIdDep

router = APIRouter(prefix="/sessions/{session_id}/graph", tags=["graph"])


# --- Request Models ---


class NodeCreateRequest(BaseModel):
    """Request body for adding a new node to the infrastructure graph."""

    name: str = Field(description="Service display name")
    service_type: str = Field(description="Cloud service type identifier")
    category: ServiceCategory = Field(description="Service category")
    region: str = Field(description="Deployment region")
    size: str | None = Field(default=None, description="Resource size descriptor")
    status: ServiceStatus = Field(
        default=ServiceStatus.ACTIVE, description="Current service status"
    )


class EdgeCreateRequest(BaseModel):
    """Request body for adding a new edge to the infrastructure graph."""

    source_id: str = Field(description="Source node ID")
    target_id: str = Field(description="Target node ID")
    relationship_type: RelationshipType = Field(description="Edge relationship type")


# --- Response Models ---


class GraphDataResponse(BaseModel):
    """Response model for the full infrastructure graph."""

    nodes: list[ServiceNode] = Field(default_factory=list)
    edges: list[DependencyEdge] = Field(default_factory=list)


class NodeResponse(BaseModel):
    """Response model for a single node."""

    id: str
    name: str
    service_type: str
    category: ServiceCategory
    region: str
    size: str | None = None
    status: ServiceStatus


class EdgeResponse(BaseModel):
    """Response model for a single edge."""

    id: str
    source_id: str
    target_id: str
    relationship_type: RelationshipType


# --- Endpoints ---


@router.get("")
async def get_graph(session_id: SessionIdDep, neo4j: Neo4jDep) -> GraphDataResponse:
    """Get the full infrastructure graph for a session.

    Returns all nodes (service instances) and edges (dependencies)
    in the session's Infrastructure Knowledge Graph.
    """
    graph_data = await neo4j.get_full_graph(session_id)
    nodes = [ServiceNode(**n) for n in graph_data.get("nodes", [])]
    edges = [DependencyEdge(**e) for e in graph_data.get("edges", [])]
    return GraphDataResponse(nodes=nodes, edges=edges)


@router.post("/nodes", status_code=201)
async def add_node(
    session_id: SessionIdDep, node: NodeCreateRequest, neo4j: Neo4jDep
) -> NodeResponse:
    """Add a service node to the infrastructure graph.

    Creates a new ServiceInstance node linked to the session.
    """
    import uuid

    node_id = str(uuid.uuid4())
    node_data = {
        "id": node_id,
        "name": node.name,
        "service_type": node.service_type,
        "category": node.category.value,
        "region": node.region,
        "size": node.size or "",
        "status": node.status.value,
    }
    await neo4j.add_infra_node(session_id, node_data)
    return NodeResponse(
        id=node_id,
        name=node.name,
        service_type=node.service_type,
        category=node.category,
        region=node.region,
        size=node.size,
        status=node.status,
    )


@router.delete("/nodes/{node_id}", status_code=204)
async def remove_node(
    session_id: SessionIdDep, node_id: str, neo4j: Neo4jDep
) -> Response:
    """Remove a service node and its relationships from the graph."""
    await neo4j.remove_infra_node(session_id, node_id)
    return Response(status_code=204)


@router.post("/edges", status_code=201)
async def add_edge(
    session_id: SessionIdDep, edge: EdgeCreateRequest, neo4j: Neo4jDep
) -> EdgeResponse:
    """Add a dependency edge between two service nodes."""
    import uuid

    edge_id = str(uuid.uuid4())
    await neo4j.add_infra_edge(
        session_id=session_id,
        source_id=edge.source_id,
        target_id=edge.target_id,
        relationship_type=edge.relationship_type.value,
        edge_id=edge_id,
    )
    return EdgeResponse(
        id=edge_id,
        source_id=edge.source_id,
        target_id=edge.target_id,
        relationship_type=edge.relationship_type,
    )


@router.delete("/edges/{edge_id}", status_code=204)
async def remove_edge(
    session_id: SessionIdDep, edge_id: str, neo4j: Neo4jDep
) -> Response:
    """Remove a dependency edge from the infrastructure graph."""
    await neo4j.remove_infra_edge(session_id, edge_id)
    return Response(status_code=204)
