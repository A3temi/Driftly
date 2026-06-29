"""FastAPI dependency injection definitions.

Provides shared dependencies for route handlers including:
- Neo4j client access (from app lifespan state)
- Configured Qwen LLM instance
- Session ID extraction from path parameters
"""

import os
from typing import Annotated

from fastapi import Depends, Path, Request
from langchain_openai import ChatOpenAI

from agent.shared.neo4j_client import Neo4jClient


def get_neo4j_client(request: Request) -> Neo4jClient:
    """Dependency that returns the Neo4j client initialized at app startup.

    The client is stored in app.state during the lifespan context manager.

    Args:
        request: The incoming FastAPI request (used to access app state).

    Returns:
        The shared Neo4jClient instance.
    """
    return request.app.state.neo4j


def get_llm() -> ChatOpenAI:
    """Dependency that returns a configured Qwen Cloud LLM instance.

    Uses the OpenAI-compatible endpoint at dashscope-intl.aliyuncs.com.
    Configuration is read from environment variables.

    Returns:
        Configured ChatOpenAI instance pointing to Qwen Cloud.
    """
    api_key = os.environ.get("QWEN_API_KEY", "not-set")
    model = os.environ.get("QWEN_MODEL", "qwen-plus")
    temperature = float(os.environ.get("QWEN_TEMPERATURE", "0.1"))

    return ChatOpenAI(
        model=model,
        base_url=os.environ.get(
            "QWEN_API_BASE",
            "https://dashscope-intl.aliyuncs.com/compatible-mode/v1",
        ),
        api_key=api_key,
        max_retries=3,
        timeout=30,
        temperature=temperature,
    )


def get_session_id(
    session_id: Annotated[str, Path(description="Unique migration session identifier")],
) -> str:
    """Dependency that extracts and validates session_id from the URL path.

    Args:
        session_id: The session ID path parameter.

    Returns:
        The validated session ID string.
    """
    return session_id


# Type aliases for cleaner dependency injection in route signatures
Neo4jDep = Annotated[Neo4jClient, Depends(get_neo4j_client)]
LLMDep = Annotated[ChatOpenAI, Depends(get_llm)]
SessionIdDep = Annotated[str, Depends(get_session_id)]
