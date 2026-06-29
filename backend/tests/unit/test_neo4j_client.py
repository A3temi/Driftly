"""Unit tests for Neo4jClient with mocked Neo4j driver."""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from agent.shared.exceptions import Neo4jError
from agent.shared.neo4j_client import Neo4jClient


@pytest.fixture
def client():
    """Create a Neo4jClient instance without connecting."""
    return Neo4jClient(
        uri="bolt://localhost:7687",
        user="neo4j",
        password="test",
    )


@pytest.fixture
def mock_driver():
    """Create a mock AsyncDriver."""
    driver = AsyncMock()
    driver.verify_connectivity = AsyncMock()
    driver.close = AsyncMock()
    return driver


@pytest.fixture
def connected_client(client, mock_driver):
    """Create a Neo4jClient with a mock driver already set."""
    client._driver = mock_driver
    return client


# ─── Connection Lifecycle Tests ─────────────────────────────────────────


@pytest.mark.asyncio
async def test_connect_success(client):
    """connect() initializes driver and verifies connectivity."""
    mock_driver = AsyncMock()
    mock_driver.verify_connectivity = AsyncMock()

    with patch(
        "agent.shared.neo4j_client.AsyncGraphDatabase.driver",
        return_value=mock_driver,
    ):
        await client.connect()

    assert client._driver is mock_driver
    mock_driver.verify_connectivity.assert_awaited_once()


@pytest.mark.asyncio
async def test_connect_auth_failure(client):
    """connect() raises Neo4jError on authentication failure."""
    from neo4j.exceptions import AuthError

    mock_driver = AsyncMock()
    mock_driver.verify_connectivity = AsyncMock(side_effect=AuthError("bad creds"))
    mock_driver.close = AsyncMock()

    with patch(
        "agent.shared.neo4j_client.AsyncGraphDatabase.driver",
        return_value=mock_driver,
    ):
        with pytest.raises(Neo4jError, match="Authentication failed"):
            await client.connect()

    assert client._driver is None


@pytest.mark.asyncio
async def test_connect_service_unavailable(client):
    """connect() raises Neo4jError when Neo4j is unreachable."""
    from neo4j.exceptions import ServiceUnavailable

    mock_driver = AsyncMock()
    mock_driver.verify_connectivity = AsyncMock(
        side_effect=ServiceUnavailable("connection refused")
    )
    mock_driver.close = AsyncMock()

    with patch(
        "agent.shared.neo4j_client.AsyncGraphDatabase.driver",
        return_value=mock_driver,
    ):
        with pytest.raises(Neo4jError, match="service unavailable"):
            await client.connect()

    assert client._driver is None


@pytest.mark.asyncio
async def test_close(connected_client, mock_driver):
    """close() calls driver.close() and sets driver to None."""
    await connected_client.close()

    mock_driver.close.assert_awaited_once()
    assert connected_client._driver is None


@pytest.mark.asyncio
async def test_close_when_not_connected(client):
    """close() is a no-op when not connected."""
    await client.close()  # Should not raise
    assert client._driver is None


@pytest.mark.asyncio
async def test_health_check_healthy(connected_client, mock_driver):
    """health_check() returns True when connectivity is verified."""
    result = await connected_client.health_check()
    assert result is True
    mock_driver.verify_connectivity.assert_awaited_once()


@pytest.mark.asyncio
async def test_health_check_unhealthy(connected_client, mock_driver):
    """health_check() returns False when connectivity fails."""
    mock_driver.verify_connectivity = AsyncMock(side_effect=Exception("timeout"))

    result = await connected_client.health_check()
    assert result is False


@pytest.mark.asyncio
async def test_health_check_not_connected(client):
    """health_check() returns False when client is not connected."""
    result = await client.health_check()
    assert result is False


def test_ensure_connected_raises_when_not_connected(client):
    """_ensure_connected() raises Neo4jError if no driver."""
    with pytest.raises(Neo4jError, match="not connected"):
        client._ensure_connected()


# ─── Context Manager Tests ──────────────────────────────────────────────


@pytest.mark.asyncio
async def test_context_manager():
    """async with Neo4jClient() connects and closes."""
    mock_driver = AsyncMock()
    mock_driver.verify_connectivity = AsyncMock()
    mock_driver.close = AsyncMock()

    with patch(
        "agent.shared.neo4j_client.AsyncGraphDatabase.driver",
        return_value=mock_driver,
    ):
        async with Neo4jClient(uri="bolt://test:7687", user="u", password="p") as c:
            assert c._driver is mock_driver

    mock_driver.close.assert_awaited_once()


# ─── Cost KG Operations Tests ───────────────────────────────────────────


@pytest.mark.asyncio
async def test_get_service_pricing_found(connected_client, mock_driver):
    """get_service_pricing returns service data with pricing tiers."""
    mock_record = MagicMock()
    mock_record.__getitem__ = lambda self, key: {
        "s": {"name": "compute-engine", "provider": "gcp", "billing_unit": "hours"},
        "tiers": [{"tier": "standard", "price": 0.05}],
    }[key]

    mock_result = AsyncMock()
    mock_result.single = AsyncMock(return_value=mock_record)

    mock_session = AsyncMock()
    mock_session.run = AsyncMock(return_value=mock_result)
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=False)

    mock_driver.session = MagicMock(return_value=mock_session)

    result = await connected_client.get_service_pricing("gcp", "compute-engine")

    assert result is not None
    assert result["name"] == "compute-engine"
    assert result["pricing_tiers"] == [{"tier": "standard", "price": 0.05}]


@pytest.mark.asyncio
async def test_get_service_pricing_not_found(connected_client, mock_driver):
    """get_service_pricing returns None when service doesn't exist."""
    mock_result = AsyncMock()
    mock_result.single = AsyncMock(return_value=None)

    mock_session = AsyncMock()
    mock_session.run = AsyncMock(return_value=mock_result)
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=False)

    mock_driver.session = MagicMock(return_value=mock_session)

    result = await connected_client.get_service_pricing("gcp", "nonexistent")
    assert result is None


@pytest.mark.asyncio
async def test_get_service_pricing_error(connected_client, mock_driver):
    """get_service_pricing raises Neo4jError on driver failure."""
    from neo4j.exceptions import Neo4jError as DriverError

    mock_session = AsyncMock()
    mock_session.run = AsyncMock(side_effect=DriverError("query failed"))
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=False)

    mock_driver.session = MagicMock(return_value=mock_session)

    with pytest.raises(Neo4jError, match="Failed to query service pricing"):
        await connected_client.get_service_pricing("gcp", "compute")


@pytest.mark.asyncio
async def test_get_all_services(connected_client, mock_driver):
    """get_all_services returns list of service dicts."""
    mock_result = AsyncMock()
    mock_result.data = AsyncMock(
        return_value=[
            {"s": {"name": "compute", "provider": "gcp"}},
            {"s": {"name": "storage", "provider": "gcp"}},
        ]
    )

    mock_session = AsyncMock()
    mock_session.run = AsyncMock(return_value=mock_result)
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=False)

    mock_driver.session = MagicMock(return_value=mock_session)

    result = await connected_client.get_all_services("gcp")

    assert len(result) == 2
    assert result[0]["name"] == "compute"
    assert result[1]["name"] == "storage"


@pytest.mark.asyncio
async def test_get_all_services_with_category(connected_client, mock_driver):
    """get_all_services passes category filter to query."""
    mock_result = AsyncMock()
    mock_result.data = AsyncMock(return_value=[{"s": {"name": "rds", "provider": "aws"}}])

    mock_session = AsyncMock()
    mock_session.run = AsyncMock(return_value=mock_result)
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=False)

    mock_driver.session = MagicMock(return_value=mock_session)

    result = await connected_client.get_all_services("aws", category="database")

    assert len(result) == 1
    # Verify the query contained category filter
    call_args = mock_session.run.call_args
    assert "category" in call_args[0][0]  # Query string contains category


# ─── Infrastructure KG Operations Tests ─────────────────────────────────


@pytest.mark.asyncio
async def test_create_infra_graph(connected_client, mock_driver):
    """create_infra_graph creates session and service nodes."""
    mock_result = AsyncMock()
    mock_result.single = AsyncMock(return_value=None)

    mock_session = AsyncMock()
    mock_session.run = AsyncMock(return_value=mock_result)
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=False)

    mock_driver.session = MagicMock(return_value=mock_session)

    services = [
        {
            "id": "svc-1",
            "name": "my-vm",
            "service_type": "compute",
            "category": "compute",
            "region": "us-east1",
            "size": "n1-standard-1",
            "status": "active",
            "resource_id": "res-123",
        }
    ]

    result = await connected_client.create_infra_graph("session-1", services)

    assert result == "session-1"
    # 1 call for session MERGE + 1 for each service = 2 calls
    assert mock_session.run.call_count == 2


@pytest.mark.asyncio
async def test_add_infra_node(connected_client, mock_driver):
    """add_infra_node returns the node id."""
    mock_result = AsyncMock()

    mock_session = AsyncMock()
    mock_session.run = AsyncMock(return_value=mock_result)
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=False)

    mock_driver.session = MagicMock(return_value=mock_session)

    node = {
        "id": "svc-2",
        "name": "my-bucket",
        "service_type": "storage",
        "category": "storage",
        "region": "us-west1",
        "size": "standard",
        "status": "active",
    }

    result = await connected_client.add_infra_node("session-1", node)
    assert result == "svc-2"


@pytest.mark.asyncio
async def test_remove_infra_node_found(connected_client, mock_driver):
    """remove_infra_node returns True when node was deleted."""
    mock_record = MagicMock()
    mock_record.__getitem__ = lambda self, key: 1  # deleted count = 1

    mock_result = AsyncMock()
    mock_result.single = AsyncMock(return_value=mock_record)

    mock_session = AsyncMock()
    mock_session.run = AsyncMock(return_value=mock_result)
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=False)

    mock_driver.session = MagicMock(return_value=mock_session)

    result = await connected_client.remove_infra_node("session-1", "svc-1")
    assert result is True


@pytest.mark.asyncio
async def test_remove_infra_node_not_found(connected_client, mock_driver):
    """remove_infra_node returns False when node doesn't exist."""
    mock_record = MagicMock()
    mock_record.__getitem__ = lambda self, key: 0  # deleted count = 0

    mock_result = AsyncMock()
    mock_result.single = AsyncMock(return_value=mock_record)

    mock_session = AsyncMock()
    mock_session.run = AsyncMock(return_value=mock_result)
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=False)

    mock_driver.session = MagicMock(return_value=mock_session)

    result = await connected_client.remove_infra_node("session-1", "nonexistent")
    assert result is False


@pytest.mark.asyncio
async def test_add_infra_edge(connected_client, mock_driver):
    """add_infra_edge returns the edge id."""
    mock_result = AsyncMock()

    mock_session = AsyncMock()
    mock_session.run = AsyncMock(return_value=mock_result)
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=False)

    mock_driver.session = MagicMock(return_value=mock_session)

    result = await connected_client.add_infra_edge(
        "session-1", "svc-1", "svc-2", "network", "edge-1"
    )
    assert result == "edge-1"


@pytest.mark.asyncio
async def test_remove_infra_edge_found(connected_client, mock_driver):
    """remove_infra_edge returns True when edge was deleted."""
    mock_record = MagicMock()
    mock_record.__getitem__ = lambda self, key: 1

    mock_result = AsyncMock()
    mock_result.single = AsyncMock(return_value=mock_record)

    mock_session = AsyncMock()
    mock_session.run = AsyncMock(return_value=mock_result)
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=False)

    mock_driver.session = MagicMock(return_value=mock_session)

    result = await connected_client.remove_infra_edge("session-1", "edge-1")
    assert result is True


@pytest.mark.asyncio
async def test_get_dependency_order_linear(connected_client, mock_driver):
    """get_dependency_order produces correct topological order for a chain."""
    # A depends on B, B depends on C → order should be C, B, A
    mock_result = AsyncMock()
    mock_result.data = AsyncMock(
        return_value=[
            {"id": "A", "dependencies": ["B"]},
            {"id": "B", "dependencies": ["C"]},
            {"id": "C", "dependencies": []},
        ]
    )

    mock_session = AsyncMock()
    mock_session.run = AsyncMock(return_value=mock_result)
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=False)

    mock_driver.session = MagicMock(return_value=mock_session)

    order = await connected_client.get_dependency_order("session-1")

    # C has no deps → first, B depends on C → second, A depends on B → last
    assert order == ["C", "B", "A"]


@pytest.mark.asyncio
async def test_get_dependency_order_no_deps(connected_client, mock_driver):
    """get_dependency_order with no dependencies returns all nodes."""
    mock_result = AsyncMock()
    mock_result.data = AsyncMock(
        return_value=[
            {"id": "X", "dependencies": []},
            {"id": "Y", "dependencies": []},
        ]
    )

    mock_session = AsyncMock()
    mock_session.run = AsyncMock(return_value=mock_result)
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=False)

    mock_driver.session = MagicMock(return_value=mock_session)

    order = await connected_client.get_dependency_order("session-1")

    assert set(order) == {"X", "Y"}
    assert len(order) == 2


@pytest.mark.asyncio
async def test_get_dependency_order_cycle_detection(connected_client, mock_driver):
    """get_dependency_order raises Neo4jError when cycle exists."""
    # A -> B -> A (cycle)
    mock_result = AsyncMock()
    mock_result.data = AsyncMock(
        return_value=[
            {"id": "A", "dependencies": ["B"]},
            {"id": "B", "dependencies": ["A"]},
        ]
    )

    mock_session = AsyncMock()
    mock_session.run = AsyncMock(return_value=mock_result)
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=False)

    mock_driver.session = MagicMock(return_value=mock_session)

    with pytest.raises(Neo4jError, match="Cycle detected"):
        await connected_client.get_dependency_order("session-1")


# ─── Configuration Tests ────────────────────────────────────────────────


def test_default_config_from_env(monkeypatch):
    """Neo4jClient reads defaults from environment variables."""
    monkeypatch.setenv("NEO4J_URI", "bolt://custom:7687")
    monkeypatch.setenv("NEO4J_USER", "admin")
    monkeypatch.setenv("NEO4J_PASSWORD", "secret")

    c = Neo4jClient()
    assert c._uri == "bolt://custom:7687"
    assert c._user == "admin"
    assert c._password == "secret"


def test_explicit_config_overrides_env(monkeypatch):
    """Explicit parameters take precedence over environment variables."""
    monkeypatch.setenv("NEO4J_URI", "bolt://env:7687")

    c = Neo4jClient(uri="bolt://explicit:7687", user="u", password="p")
    assert c._uri == "bolt://explicit:7687"
    assert c._user == "u"
    assert c._password == "p"


def test_custom_pool_size():
    """max_connection_pool_size is configurable."""
    c = Neo4jClient(max_connection_pool_size=100)
    assert c._max_pool_size == 100
