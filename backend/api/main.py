"""FastAPI application entry point.

Creates the Driftly API application with:
- CORS middleware (configurable origins)
- Lifespan context manager for Neo4j startup/shutdown
- All API route routers mounted under /api/v1
"""

import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from agent.shared.neo4j_client import Neo4jClient
from api.routes import chat, cost, graph, health, plan, progress, report, session

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan: startup and shutdown resources.

    Startup:
        - Initialize Neo4j client and verify connectivity
    Shutdown:
        - Close Neo4j client and release connection pool
    """
    # Startup
    neo4j_client = Neo4jClient(
        uri=os.environ.get("NEO4J_URI", "bolt://localhost:7687"),
        user=os.environ.get("NEO4J_USER", "neo4j"),
        password=os.environ.get("NEO4J_PASSWORD", "driftly_dev"),
    )
    try:
        await neo4j_client.connect()
        logger.info("Neo4j client connected successfully")
    except Exception as e:
        logger.warning("Neo4j connection failed at startup: %s (app will still serve)", e)

    app.state.neo4j = neo4j_client

    yield

    # Shutdown
    await neo4j_client.close()
    logger.info("Neo4j client closed")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application.

    Returns:
        Configured FastAPI app with middleware and routes.
    """
    version = os.environ.get("DRIFTLY_VERSION", "0.1.0")

    app = FastAPI(
        title="Driftly API",
        description="Cloud Migration Autopilot Agent API",
        version=version,
        lifespan=lifespan,
    )

    # CORS middleware — allow all origins in dev, configurable for production
    allowed_origins = os.environ.get("CORS_ORIGINS", "*").split(",")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Mount all route routers under /api/v1
    app.include_router(health.router, prefix="/api/v1")
    app.include_router(session.router, prefix="/api/v1")
    app.include_router(chat.router, prefix="/api/v1")
    app.include_router(progress.router, prefix="/api/v1")
    app.include_router(graph.router, prefix="/api/v1")
    app.include_router(cost.router, prefix="/api/v1")
    app.include_router(plan.router, prefix="/api/v1")
    app.include_router(report.router, prefix="/api/v1")

    return app


app = create_app()
