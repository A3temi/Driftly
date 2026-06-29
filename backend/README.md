# Driftly Backend

Cloud Migration Autopilot Agent — Python backend powered by LangGraph, FastAPI, and Neo4j.

## Prerequisites

- Python 3.11+
- Neo4j 5.x (or use Docker Compose)

## Setup

```bash
# Install dependencies
pip install -e ".[dev]"

# Run development server
uvicorn api.main:app --reload --port 8000

# Run tests
pytest
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `QWEN_API_KEY` | Qwen Cloud API key | — |
| `QWEN_BASE_URL` | Qwen API base URL | `https://dashscope-intl.aliyuncs.com/compatible-mode/v1` |
| `NEO4J_URI` | Neo4j connection URI | `bolt://localhost:7687` |
| `NEO4J_USER` | Neo4j username | `neo4j` |
| `NEO4J_PASSWORD` | Neo4j password | — |

## Project Structure

```
backend/
├── agent/          # LangGraph agent layer
├── api/            # FastAPI REST + WebSocket server
├── tests/          # Unit, property, and integration tests
├── data/           # Knowledge graph seed data
├── docker/         # Container configurations
├── terraform/      # Infrastructure-as-code
└── pyproject.toml  # Project configuration
```
