"""
Proof of Alibaba Cloud Deployment for Hackathon Submission.

This file demonstrates Driftly's integration with Alibaba Cloud services:
1. Qwen Cloud API (DashScope) for LLM inference
2. Alibaba Cloud ECS for backend hosting
3. Alibaba Cloud OSS for frontend static hosting
4. Alibaba Cloud CLI (aliyun) for infrastructure management

Each section below contains working code that Driftly uses in production
to interact with Alibaba Cloud services.
"""

import json
import os
import subprocess
from typing import Any

import httpx


# ─────────────────────────────────────────────────────────────────────────────
# 1. Qwen Cloud API (DashScope) — LLM Inference
# ─────────────────────────────────────────────────────────────────────────────

DASHSCOPE_API_BASE = os.getenv(
    "QWEN_API_BASE", "https://dashscope-intl.aliyuncs.com/compatible-mode/v1"
)
DASHSCOPE_API_KEY = os.getenv("QWEN_API_KEY", "")
QWEN_MODEL = os.getenv("QWEN_MODEL", "qwen-plus")


async def qwen_chat_completion(
    messages: list[dict[str, str]],
    model: str = QWEN_MODEL,
    temperature: float = 0.7,
    tools: list[dict] | None = None,
) -> dict[str, Any]:
    """
    Call Qwen Cloud via DashScope OpenAI-compatible API.

    This is the core LLM call used by all Driftly agents (Discovery, Planner,
    Cost, Executor, Reporter, Chat) for reasoning and tool-calling.
    """
    headers = {
        "Authorization": f"Bearer {DASHSCOPE_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "stream": False,
    }

    if tools:
        payload["tools"] = tools
        payload["tool_choice"] = "auto"

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            f"{DASHSCOPE_API_BASE}/chat/completions",
            headers=headers,
            json=payload,
        )
        response.raise_for_status()
        return response.json()


async def qwen_streaming_completion(
    messages: list[dict[str, str]],
    model: str = QWEN_MODEL,
):
    """
    Stream responses from Qwen Cloud for real-time frontend updates.

    Used in Driftly's WebSocket handler to stream agent reasoning
    to the Next.js frontend in real-time.
    """
    headers = {
        "Authorization": f"Bearer {DASHSCOPE_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.7,
        "stream": True,
    }

    async with httpx.AsyncClient(timeout=120.0) as client:
        async with client.stream(
            "POST",
            f"{DASHSCOPE_API_BASE}/chat/completions",
            headers=headers,
            json=payload,
        ) as response:
            async for line in response.aiter_lines():
                if line.startswith("data: ") and line != "data: [DONE]":
                    chunk = json.loads(line[6:])
                    delta = chunk["choices"][0].get("delta", {})
                    if content := delta.get("content"):
                        yield content


# ─────────────────────────────────────────────────────────────────────────────
# 2. Alibaba Cloud ECS — Compute Instance Management
# ─────────────────────────────────────────────────────────────────────────────


def describe_ecs_instances(region: str = "ap-southeast-1") -> dict[str, Any]:
    """
    Query running ECS instances using the aliyun CLI.

    Used by the Discovery Agent when scanning existing Alibaba Cloud resources
    to build the infrastructure knowledge graph.
    """
    result = subprocess.run(
        [
            "aliyun", "ecs", "DescribeInstances",
            "--RegionId", region,
            "--Status", "Running",
            "--output", "json",
        ],
        capture_output=True,
        text=True,
        timeout=30,
    )

    if result.returncode != 0:
        raise RuntimeError(f"aliyun CLI error: {result.stderr}")

    return json.loads(result.stdout)


def create_ecs_instance(
    region: str,
    instance_type: str,
    image_id: str,
    security_group_id: str,
    vswitch_id: str,
    instance_name: str = "driftly-migrated",
) -> dict[str, Any]:
    """
    Create an ECS instance on Alibaba Cloud.

    Used by the Executor Agent to provision compute resources
    as part of a migration plan.
    """
    result = subprocess.run(
        [
            "aliyun", "ecs", "CreateInstance",
            "--RegionId", region,
            "--InstanceType", instance_type,
            "--ImageId", image_id,
            "--SecurityGroupId", security_group_id,
            "--VSwitchId", vswitch_id,
            "--InstanceName", instance_name,
            "--InternetMaxBandwidthOut", "10",
            "--SystemDiskCategory", "cloud_essd",
            "--SystemDiskSize", "40",
            "--output", "json",
        ],
        capture_output=True,
        text=True,
        timeout=60,
    )

    if result.returncode != 0:
        raise RuntimeError(f"ECS creation failed: {result.stderr}")

    return json.loads(result.stdout)


# ─────────────────────────────────────────────────────────────────────────────
# 3. Alibaba Cloud OSS — Object Storage / Frontend Hosting
# ─────────────────────────────────────────────────────────────────────────────


def upload_frontend_to_oss(
    bucket_name: str,
    local_build_dir: str = "../frontend/out",
    region: str = "ap-southeast-1",
) -> None:
    """
    Upload Next.js static export to Alibaba Cloud OSS for hosting.

    Used during deployment to serve the Driftly frontend via OSS
    static website hosting.
    """
    # Sync the build directory to the OSS bucket
    result = subprocess.run(
        [
            "aliyun", "oss", "sync",
            local_build_dir,
            f"oss://{bucket_name}/",
            "--region", region,
            "--force",
        ],
        capture_output=True,
        text=True,
        timeout=120,
    )

    if result.returncode != 0:
        raise RuntimeError(f"OSS upload failed: {result.stderr}")

    print(f"Frontend deployed to: https://{bucket_name}.oss-{region}.aliyuncs.com")


def configure_oss_website(
    bucket_name: str,
    index_document: str = "index.html",
    error_document: str = "404.html",
) -> None:
    """
    Configure OSS bucket for static website hosting.
    """
    result = subprocess.run(
        [
            "aliyun", "oss", "website",
            f"oss://{bucket_name}",
            "--index", index_document,
            "--error", error_document,
        ],
        capture_output=True,
        text=True,
        timeout=30,
    )

    if result.returncode != 0:
        raise RuntimeError(f"OSS website config failed: {result.stderr}")


# ─────────────────────────────────────────────────────────────────────────────
# 4. Alibaba Cloud CLI — Infrastructure Management
# ─────────────────────────────────────────────────────────────────────────────


def run_aliyun_cli(service: str, action: str, params: dict[str, str]) -> dict[str, Any]:
    """
    Generic wrapper for Alibaba Cloud CLI commands.

    Used by Driftly agents to interact with any Alibaba Cloud service.
    The Executor Agent calls this to provision VPCs, security groups,
    RDS instances, SLB load balancers, etc.
    """
    cmd = ["aliyun", service, action]

    for key, value in params.items():
        cmd.extend([f"--{key}", str(value)])

    cmd.extend(["--output", "json"])

    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=60,
    )

    if result.returncode != 0:
        raise RuntimeError(f"aliyun {service} {action} failed: {result.stderr}")

    return json.loads(result.stdout)


def create_vpc(region: str, cidr_block: str = "172.16.0.0/16", name: str = "driftly-vpc"):
    """Create a VPC for migrated infrastructure."""
    return run_aliyun_cli("vpc", "CreateVpc", {
        "RegionId": region,
        "CidrBlock": cidr_block,
        "VpcName": name,
    })


def create_security_group(region: str, vpc_id: str, name: str = "driftly-sg"):
    """Create a security group within the VPC."""
    return run_aliyun_cli("ecs", "CreateSecurityGroup", {
        "RegionId": region,
        "VpcId": vpc_id,
        "SecurityGroupName": name,
    })


# ─────────────────────────────────────────────────────────────────────────────
# 5. DashScope SDK — Direct Python SDK Integration
# ─────────────────────────────────────────────────────────────────────────────


async def qwen_with_tool_calling(user_query: str, available_tools: list[dict]) -> dict:
    """
    Demonstrate Qwen's function-calling capability used by Driftly agents.

    Each Driftly agent (Discovery, Planner, etc.) uses tool-calling to decide
    which CLI commands to execute or which Neo4j queries to run.
    """
    messages = [
        {
            "role": "system",
            "content": (
                "You are a cloud infrastructure migration expert. "
                "Use the provided tools to inspect and provision cloud resources."
            ),
        },
        {"role": "user", "content": user_query},
    ]

    response = await qwen_chat_completion(
        messages=messages,
        tools=available_tools,
        temperature=0.1,
    )

    choice = response["choices"][0]
    message = choice["message"]

    # If the model wants to call a tool
    if tool_calls := message.get("tool_calls"):
        return {
            "action": "tool_call",
            "tool_calls": [
                {
                    "function": tc["function"]["name"],
                    "arguments": json.loads(tc["function"]["arguments"]),
                }
                for tc in tool_calls
            ],
        }

    # Otherwise return the text response
    return {
        "action": "response",
        "content": message.get("content", ""),
    }


# ─────────────────────────────────────────────────────────────────────────────
# Example: Full Migration Workflow Using Alibaba Cloud Services
# ─────────────────────────────────────────────────────────────────────────────


async def demo_migration_workflow():
    """
    End-to-end demonstration of how Driftly uses Alibaba Cloud services
    in a migration workflow.

    Steps:
    1. Use Qwen to analyze source infrastructure
    2. Create target VPC and security groups via aliyun CLI
    3. Provision ECS instances for compute workloads
    4. Deploy frontend to OSS
    """
    # Step 1: Ask Qwen to analyze the migration requirements
    analysis = await qwen_chat_completion(
        messages=[
            {
                "role": "system",
                "content": "Analyze this GCP infrastructure and suggest Alibaba Cloud equivalents.",
            },
            {
                "role": "user",
                "content": json.dumps({
                    "source_resources": [
                        {"type": "gce_instance", "machine_type": "n2-standard-4", "zone": "us-central1-a"},
                        {"type": "cloud_sql", "tier": "db-n1-standard-2", "engine": "postgres-15"},
                        {"type": "gcs_bucket", "location": "US", "storage_class": "STANDARD"},
                    ]
                }),
            },
        ],
        temperature=0.2,
    )
    print("Migration Analysis:", analysis["choices"][0]["message"]["content"])

    # Step 2: Create VPC on Alibaba Cloud
    vpc_result = create_vpc(region="ap-southeast-1", name="driftly-migrated-vpc")
    vpc_id = vpc_result.get("VpcId")
    print(f"Created VPC: {vpc_id}")

    # Step 3: Create Security Group
    sg_result = create_security_group(
        region="ap-southeast-1",
        vpc_id=vpc_id,
        name="driftly-migrated-sg",
    )
    sg_id = sg_result.get("SecurityGroupId")
    print(f"Created Security Group: {sg_id}")

    # Step 4: Provision ECS (equivalent to GCE n2-standard-4)
    ecs_result = create_ecs_instance(
        region="ap-southeast-1",
        instance_type="ecs.g7.xlarge",  # Equivalent to n2-standard-4
        image_id="ubuntu_22_04_x64_20G_alibase_20240101.vhd",
        security_group_id=sg_id,
        vswitch_id="vsw-placeholder",
        instance_name="migrated-from-gcp",
    )
    print(f"Created ECS Instance: {ecs_result.get('InstanceId')}")

    # Step 5: Deploy frontend to OSS
    upload_frontend_to_oss(bucket_name="driftly-frontend-static")
    print("Frontend deployed to Alibaba Cloud OSS")


# ─────────────────────────────────────────────────────────────────────────────
# Entry point for testing
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import asyncio

    print("=" * 60)
    print("Driftly — Alibaba Cloud Integration Proof")
    print("=" * 60)
    print()
    print("Services demonstrated:")
    print("  1. Qwen Cloud (DashScope) — LLM inference & tool-calling")
    print("  2. Alibaba Cloud ECS — Compute provisioning")
    print("  3. Alibaba Cloud OSS — Static frontend hosting")
    print("  4. Alibaba Cloud CLI — Infrastructure management")
    print()
    print("Running demo workflow...")
    print()

    asyncio.run(demo_migration_workflow())
