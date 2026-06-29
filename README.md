<p align="center">
  <img src="docs/assets/logo.png" alt="Driftly Logo" width="120" />
</p>

<h1 align="center">Driftly — Cloud Migration Autopilot Agent</h1>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License: MIT" /></a>
  <img src="https://img.shields.io/badge/Track%204-Autopilot%20Agent-blueviolet" alt="Track 4: Autopilot Agent" />
  <img src="https://img.shields.io/badge/LLM-Qwen%20Cloud-orange" alt="Qwen Cloud" />
  <img src="https://img.shields.io/badge/python-3.11%2B-blue" alt="Python 3.11+" />
  <img src="https://img.shields.io/badge/Next.js-14-black" alt="Next.js 14" />
</p>

<p align="center">
  <strong>AI-powered open-source tool for migrating GCP/AWS infrastructure to Alibaba Cloud</strong>
</p>

---

## What is Driftly?

Driftly is an autonomous agent that discovers, plans, and executes cloud infrastructure migrations from AWS or GCP to Alibaba Cloud. It combines LLM reasoning (Qwen) with a knowledge graph (Neo4j) to understand infrastructure dependencies, estimate costs, generate migration plans, and execute them — all with human-in-the-loop approval at critical steps.

## Features

- **Infrastructure Discovery** — Scans source cloud accounts via CLI and builds a dependency graph
- **Knowledge Graph Mapping** — Stores resources and relationships in Neo4j for intelligent planning
- **Migration Planning** — Generates ordered migration steps respecting dependencies
- **Cost Estimation** — Compares pricing between source and target clouds
- **Automated Execution** — Provisions Alibaba Cloud resources via Terraform and CLI
- **Real-time Streaming** — WebSocket-based progress updates with live agent reasoning
- **Interactive Chat** — Ask the agent questions about your infrastructure at any time
- **Migration Reports** — Generates detailed post-migration summaries
- **Human-in-the-Loop** — Requires approval before destructive operations

## Architecture

```mermaid
graph TD
    A[Next.js Frontend] -->|WebSocket + REST| B[FastAPI Backend]
    B --> C[LangGraph Orchestrator]
    C --> D[Discovery Agent]
    C --> E[Planner Agent]
    C --> F[Cost Agent]
    C --> G[Executor Agent]
    C --> H[Reporter Agent]
    C --> I[Chat Agent]
    D --> J[gcloud / aws CLI]
    E --> K[(Neo4j Knowledge Graph)]
    F --> K
    G --> L[aliyun CLI / Terraform]
    C --> M[Qwen Cloud LLM via DashScope]
    K --> N[Infrastructure DB]
    K --> O[Cost DB]
```

## Quick Start

### Prerequisites

| Tool | Version |
|------|---------|
| Python | 3.11+ |
| Node.js | 20+ |
| Docker & Docker Compose | Latest |
| gcloud CLI | Latest |
| aws CLI | v2 |
| aliyun CLI | Latest |

### 1. Clone the repository

```bash
git clone https://github.com/your-org/driftly.git
cd driftly
```

### 2. Configure environment

```bash
cp docker/.env.example docker/.env
```

Edit `docker/.env` and set the required values:

```env
QWEN_API_KEY=your_dashscope_api_key
NEO4J_PASSWORD=your_secure_password
```

### 3. Start with Docker Compose

```bash
cd docker
docker compose up --build
```

### 4. Access the application

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |
| Neo4j Browser | http://localhost:7474 |

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `QWEN_API_KEY` | ✅ | — | DashScope API key for Qwen Cloud |
| `QWEN_API_BASE` | ❌ | `https://dashscope-intl.aliyuncs.com/compatible-mode/v1` | Qwen API base URL |
| `QWEN_MODEL` | ❌ | `qwen-plus` | Qwen model name |
| `NEO4J_PASSWORD` | ✅ | `driftly_dev` | Neo4j database password |
| `NEO4J_URI` | ❌ | `bolt://neo4j:7687` | Neo4j connection URI |
| `LOG_LEVEL` | ❌ | `info` | Logging level |
| `NEXT_PUBLIC_API_URL` | ❌ | `http://localhost:8000` | Backend API URL for frontend |
| `NEXT_PUBLIC_WS_URL` | ❌ | `ws://localhost:8000` | WebSocket URL for frontend |

## Project Structure

```
driftly/
├── backend/
│   ├── agent/
│   │   ├── agents/           # Sub-agents (discovery, planner, cost, executor, reporter, chat)
│   │   ├── orchestrator.py   # LangGraph multi-agent orchestrator
│   │   ├── llm.py            # Qwen Cloud LLM configuration
│   │   └── router.py         # Agent routing logic
│   ├── api/                  # FastAPI routes and WebSocket handlers
│   ├── models/               # Pydantic schemas
│   ├── services/             # Neo4j, CLI, and cloud service integrations
│   ├── terraform/            # Alibaba Cloud IaC deployment configs
│   ├── alibaba_cloud_proof.py # Alibaba Cloud integration proof
│   └── pyproject.toml
├── frontend/
│   ├── app/                  # Next.js 14 App Router pages
│   ├── components/           # React components (graph viz, chat, dashboard)
│   └── package.json
├── docker/
│   ├── docker-compose.yml    # Full-stack orchestration
│   ├── Dockerfile.backend
│   ├── Dockerfile.frontend
│   └── .env.example
├── README.md
├── DEMO.md
└── LICENSE
```

## Technology Stack

| Layer | Technology |
|-------|-----------|
| LLM | Qwen Cloud (via DashScope API) |
| Agent Framework | LangGraph |
| Backend | FastAPI, Python 3.11 |
| Knowledge Graph | Neo4j (dual-database: infra + cost) |
| Frontend | Next.js 14, React 18, Tailwind CSS |
| Visualization | react-force-graph-2d, Recharts |
| Infrastructure | Terraform, Alibaba Cloud CLI |
| Containerization | Docker Compose |
| Cloud Target | Alibaba Cloud (ECS, OSS, VPC) |

## Hackathon Submission

### Track 4 — Autopilot Agent

Driftly demonstrates an **autonomous AI agent** that:

1. **Discovers** existing cloud infrastructure across AWS/GCP accounts
2. **Understands** resource dependencies via a knowledge graph
3. **Plans** migration steps with cost optimization
4. **Executes** provisioning on Alibaba Cloud autonomously
5. **Reports** migration outcomes with before/after comparisons

### What Makes This an Autopilot Agent?

- Multi-step autonomous reasoning powered by Qwen Cloud
- Tool-calling architecture (CLI, Terraform, Neo4j queries)
- Human-in-the-loop approval gates for safety
- Real-time streaming of agent thought process
- Knowledge graph for persistent state and dependency tracking

### Alibaba Cloud Services Used

- **Qwen Cloud (DashScope)** — LLM inference for all agent reasoning
- **Alibaba Cloud ECS** — Target compute deployment
- **Alibaba Cloud OSS** — Static frontend hosting
- **Alibaba Cloud CLI (aliyun)** — Infrastructure management commands

## Contributing

We welcome contributions! Please open an issue or PR.

## License

[MIT](LICENSE) © 2024 Driftly Contributors
