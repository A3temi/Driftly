# Driftly — Demo

## Video Demo

🎬 **[Watch the 3-minute demo on YouTube](https://youtu.be/YOUR_VIDEO_ID_HERE)**

---

## Demo Walkthrough

The demo video showcases a full migration workflow from GCP to Alibaba Cloud:

### 0:00 – 0:30 | Introduction
- Brief overview of what Driftly does
- Show the dashboard landing page

### 0:30 – 1:00 | Infrastructure Discovery
- Connect to a GCP project with sample resources (VMs, Cloud SQL, GCS buckets)
- Agent autonomously scans and discovers all resources
- Dependency graph populates in real-time on the frontend

### 1:00 – 1:45 | Migration Planning & Cost Estimation
- Agent generates an ordered migration plan
- Cost comparison chart shows source vs. target pricing
- Resource mapping: GCE → ECS, Cloud SQL → RDS, GCS → OSS

### 1:45 – 2:30 | Execution on Alibaba Cloud
- Human approves the migration plan
- Agent executes Terraform/CLI commands to provision Alibaba Cloud resources
- Real-time progress streaming with agent reasoning visible
- Qwen Cloud LLM powering every decision

### 2:30 – 3:00 | Results & Report
- Migration report generated with success/failure status per resource
- Before/after cost comparison
- Knowledge graph showing migrated infrastructure

---

## Screenshots

### Dashboard
![Dashboard](docs/screenshots/dashboard.png)

### Infrastructure Graph
![Graph](docs/screenshots/graph.png)

### Migration Plan
![Plan](docs/screenshots/plan.png)

### Cost Comparison
![Cost](docs/screenshots/cost.png)

### Execution Progress
![Execution](docs/screenshots/execution.png)

### Migration Report
![Report](docs/screenshots/report.png)

---

## Try It Yourself

```bash
cd docker
cp .env.example .env
# Add your QWEN_API_KEY
docker compose up --build
# Open http://localhost:3000
```
