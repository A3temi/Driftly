"""Script to load the Cost Knowledge Graph into Neo4j.

Loads all Cypher scripts in the correct order:
1. schema.cypher — constraints and indexes
2. seed_services.cypher — service nodes for all providers
3. seed_pricing.cypher — pricing tier nodes and relationships
4. seed_equivalency.cypher — cross-provider equivalency edges

Usage:
    python -m backend.data.cost_knowledge_graph.load
    
    Or programmatically:
        from backend.data.cost_knowledge_graph.load import load_cost_knowledge_graph
        await load_cost_knowledge_graph(neo4j_client)
"""

import asyncio
import json
import logging
import sys
from pathlib import Path

from agent.shared.neo4j_client import Neo4jClient

logger = logging.getLogger(__name__)

# Directory containing this script and the Cypher files
CKG_DIR = Path(__file__).parent

# Ordered list of Cypher files to execute
CYPHER_FILES = [
    "schema.cypher",
    "seed_services.cypher",
    "seed_pricing.cypher",
    "seed_equivalency.cypher",
]


def _parse_cypher_statements(content: str) -> list[str]:
    """Parse a Cypher file into individual statements.

    Splits on semicolons, strips comments and whitespace,
    and filters out empty statements.
    """
    statements: list[str] = []
    current = []

    for line in content.splitlines():
        stripped = line.strip()
        # Skip pure comment lines
        if stripped.startswith("//"):
            continue
        current.append(line)
        # Check if line ends with semicolon (statement terminator)
        if stripped.endswith(";"):
            stmt = "\n".join(current).strip()
            # Remove trailing semicolon for neo4j driver
            if stmt.endswith(";"):
                stmt = stmt[:-1].strip()
            if stmt:
                statements.append(stmt)
            current = []

    # Handle final statement without trailing semicolon
    if current:
        stmt = "\n".join(current).strip()
        if stmt.endswith(";"):
            stmt = stmt[:-1].strip()
        if stmt:
            statements.append(stmt)

    return statements


async def load_cost_knowledge_graph(client: Neo4jClient) -> dict:
    """Load all CKG Cypher scripts in order.

    Args:
        client: Connected Neo4jClient instance.

    Returns:
        Dict with loading statistics:
            - files_loaded: number of files processed
            - statements_executed: total statements run
            - errors: list of any errors encountered

    Raises:
        FileNotFoundError: If a required Cypher file is missing.
    """
    stats = {
        "files_loaded": 0,
        "statements_executed": 0,
        "errors": [],
    }

    for filename in CYPHER_FILES:
        filepath = CKG_DIR / filename
        if not filepath.exists():
            raise FileNotFoundError(
                f"Required CKG file not found: {filepath}"
            )

        logger.info("Loading CKG file: %s", filename)
        content = filepath.read_text(encoding="utf-8")
        statements = _parse_cypher_statements(content)

        for i, stmt in enumerate(statements):
            try:
                async with client._get_cost_session() as session:
                    await session.run(stmt)
                stats["statements_executed"] += 1
            except Exception as e:
                error_msg = (
                    f"Error in {filename} statement {i + 1}: {e}"
                )
                logger.error(error_msg)
                stats["errors"].append(error_msg)

        stats["files_loaded"] += 1
        logger.info(
            "Loaded %s: %d statements executed",
            filename,
            len(statements),
        )

    return stats


async def clear_cost_knowledge_graph(client: Neo4jClient) -> None:
    """Clear all existing CKG data before reloading.

    Removes all nodes and relationships in the cost database.
    Use with caution — this is destructive.
    """
    logger.warning("Clearing all data from Cost Knowledge Graph...")
    async with client._get_cost_session() as session:
        await session.run("MATCH (n) DETACH DELETE n")
    logger.info("Cost Knowledge Graph cleared.")


def get_version_info() -> dict:
    """Read and return the CKG version metadata."""
    version_path = CKG_DIR / "version.json"
    with open(version_path, encoding="utf-8") as f:
        return json.load(f)


async def main() -> None:
    """CLI entry point: connect to Neo4j and load the CKG."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    version_info = get_version_info()
    logger.info(
        "Loading Cost Knowledge Graph v%s (last updated: %s)",
        version_info["version"],
        version_info["last_updated"],
    )

    client = Neo4jClient()

    try:
        await client.connect()

        # Clear existing data and reload fresh
        await clear_cost_knowledge_graph(client)
        stats = await load_cost_knowledge_graph(client)

        logger.info("=" * 60)
        logger.info("CKG Loading Complete")
        logger.info("  Files loaded: %d", stats["files_loaded"])
        logger.info(
            "  Statements executed: %d", stats["statements_executed"]
        )
        if stats["errors"]:
            logger.warning("  Errors: %d", len(stats["errors"]))
            for err in stats["errors"]:
                logger.warning("    - %s", err)
        else:
            logger.info("  Errors: 0")
        logger.info("=" * 60)

        if stats["errors"]:
            sys.exit(1)
    finally:
        await client.close()


if __name__ == "__main__":
    asyncio.run(main())
