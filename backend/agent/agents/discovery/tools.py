"""Tool functions for the Discovery agent.

Provides async tool functions for listing cloud projects, scanning services,
and retrieving service details using the CLIConnector pattern.

Requirements: 2.1, 2.2, 2.3, 2.4
"""

import json
import logging
from typing import Any

from langchain_core.tools import tool

from agent.shared.exceptions import CLIError
from agent.shared.models import CloudProvider, ServiceCategory, ServiceStatus
from agent.tools.cli import CLIConnector, get_connector

logger = logging.getLogger(__name__)

# GCP service name → category mapping
GCP_SERVICE_CATEGORIES: dict[str, ServiceCategory] = {
    "compute.googleapis.com": ServiceCategory.COMPUTE,
    "container.googleapis.com": ServiceCategory.CONTAINER,
    "storage-component.googleapis.com": ServiceCategory.STORAGE,
    "storage.googleapis.com": ServiceCategory.STORAGE,
    "sqladmin.googleapis.com": ServiceCategory.DATABASE,
    "redis.googleapis.com": ServiceCategory.DATABASE,
    "spanner.googleapis.com": ServiceCategory.DATABASE,
    "bigtable.googleapis.com": ServiceCategory.DATABASE,
    "firestore.googleapis.com": ServiceCategory.DATABASE,
    "datastore.googleapis.com": ServiceCategory.DATABASE,
    "cloudfunctions.googleapis.com": ServiceCategory.SERVERLESS,
    "run.googleapis.com": ServiceCategory.SERVERLESS,
    "appengine.googleapis.com": ServiceCategory.SERVERLESS,
    "vpcaccess.googleapis.com": ServiceCategory.NETWORKING,
    "dns.googleapis.com": ServiceCategory.NETWORKING,
    "networkservices.googleapis.com": ServiceCategory.NETWORKING,
    "servicenetworking.googleapis.com": ServiceCategory.NETWORKING,
    "compute.googleapis.com/loadbalancer": ServiceCategory.NETWORKING,
}

# AWS resource type prefix → category mapping
AWS_RESOURCE_CATEGORIES: dict[str, ServiceCategory] = {
    "ec2": ServiceCategory.COMPUTE,
    "autoscaling": ServiceCategory.COMPUTE,
    "s3": ServiceCategory.STORAGE,
    "ebs": ServiceCategory.STORAGE,
    "efs": ServiceCategory.STORAGE,
    "rds": ServiceCategory.DATABASE,
    "dynamodb": ServiceCategory.DATABASE,
    "elasticache": ServiceCategory.DATABASE,
    "redshift": ServiceCategory.DATABASE,
    "lambda": ServiceCategory.SERVERLESS,
    "ecs": ServiceCategory.SERVERLESS,
    "fargate": ServiceCategory.SERVERLESS,
    "elasticloadbalancing": ServiceCategory.NETWORKING,
    "vpc": ServiceCategory.NETWORKING,
    "cloudfront": ServiceCategory.NETWORKING,
    "route53": ServiceCategory.NETWORKING,
    "eks": ServiceCategory.CONTAINER,
}


def _categorize_gcp_service(service_name: str) -> ServiceCategory:
    """Map a GCP service API name to a ServiceCategory.

    Args:
        service_name: The GCP API service name (e.g., 'compute.googleapis.com').

    Returns:
        The corresponding ServiceCategory, defaults to COMPUTE if unmapped.
    """
    return GCP_SERVICE_CATEGORIES.get(service_name, ServiceCategory.COMPUTE)


def _categorize_aws_resource(resource_arn: str) -> ServiceCategory:
    """Map an AWS resource ARN to a ServiceCategory based on the service prefix.

    Args:
        resource_arn: The AWS resource ARN string.

    Returns:
        The corresponding ServiceCategory, defaults to COMPUTE if unmapped.
    """
    # ARN format: arn:aws:service:region:account:resource
    parts = resource_arn.split(":")
    if len(parts) >= 3:
        service_prefix = parts[2].lower()
        return AWS_RESOURCE_CATEGORIES.get(service_prefix, ServiceCategory.COMPUTE)
    return ServiceCategory.COMPUTE


def _parse_gcp_projects(stdout: str) -> list[dict[str, Any]]:
    """Parse GCP project list JSON output.

    Args:
        stdout: Raw JSON string from 'gcloud projects list --format=json'.

    Returns:
        List of project dicts with id, name, and status fields.
    """
    try:
        raw_projects = json.loads(stdout)
    except (json.JSONDecodeError, TypeError):
        return []

    projects = []
    for p in raw_projects:
        projects.append({
            "id": p.get("projectId", ""),
            "name": p.get("name", ""),
            "status": p.get("lifecycleState", "UNKNOWN"),
        })
    return projects


def _parse_aws_accounts(stdout: str) -> list[dict[str, Any]]:
    """Parse AWS organizations list-accounts JSON output.

    Args:
        stdout: Raw JSON string from 'aws organizations list-accounts'.

    Returns:
        List of account dicts with id, name, and status fields.
    """
    try:
        data = json.loads(stdout)
    except (json.JSONDecodeError, TypeError):
        return []

    accounts = data.get("Accounts", [])
    projects = []
    for a in accounts:
        projects.append({
            "id": a.get("Id", ""),
            "name": a.get("Name", ""),
            "status": a.get("Status", "UNKNOWN"),
        })
    return projects


def _parse_gcp_services(stdout: str, project_id: str) -> list[dict[str, Any]]:
    """Parse GCP enabled services JSON output into normalized service dicts.

    Args:
        stdout: Raw JSON string from 'gcloud services list --format=json'.
        project_id: The project ID these services belong to.

    Returns:
        List of normalized service dicts with standard fields.
    """
    try:
        raw_services = json.loads(stdout)
    except (json.JSONDecodeError, TypeError):
        return []

    services = []
    for svc in raw_services:
        config = svc.get("config", {})
        service_name = config.get("name", svc.get("name", "unknown"))
        title = config.get("title", service_name)
        category = _categorize_gcp_service(service_name)

        services.append({
            "id": service_name,
            "name": title,
            "type": service_name,
            "category": category.value,
            "region": "global",
            "resource_id": f"projects/{project_id}/services/{service_name}",
            "status": ServiceStatus.ACTIVE.value,
        })
    return services


def _parse_aws_resources(stdout: str) -> list[dict[str, Any]]:
    """Parse AWS resource tagging API output into normalized service dicts.

    Args:
        stdout: Raw JSON string from 'aws resourcegroupstaggingapi get-resources'.

    Returns:
        List of normalized service dicts with standard fields.
    """
    try:
        data = json.loads(stdout)
    except (json.JSONDecodeError, TypeError):
        return []

    resource_list = data.get("ResourceTagMappingList", [])
    services = []
    seen_types: set[str] = set()

    for resource in resource_list:
        arn = resource.get("ResourceARN", "")
        parts = arn.split(":")
        if len(parts) < 6:
            continue

        service_type = parts[2]
        region = parts[3] if parts[3] else "us-east-1"
        resource_id = arn

        # Deduplicate by service type + region for a cleaner view
        dedup_key = f"{service_type}:{region}"
        if dedup_key in seen_types:
            # Count additional resources but don't duplicate entries
            continue
        seen_types.add(dedup_key)

        category = _categorize_aws_resource(arn)

        services.append({
            "id": f"{service_type}-{region}",
            "name": service_type,
            "type": service_type,
            "category": category.value,
            "region": region,
            "resource_id": resource_id,
            "status": ServiceStatus.ACTIVE.value,
        })
    return services


@tool
async def list_projects(provider: str) -> dict[str, Any]:
    """List all accessible projects or accounts from the source cloud provider.

    Executes the appropriate CLI command to retrieve all projects (GCP) or
    accounts (AWS) that the authenticated user has access to.

    Args:
        provider: The cloud provider ('gcp' or 'aws').

    Returns:
        A dict with 'success' (bool), 'projects' list, and 'count',
        or 'error' on failure.
    """
    connector: CLIConnector = get_connector()

    try:
        cloud_provider = CloudProvider(provider.strip().lower())
    except ValueError:
        return {
            "success": False,
            "error": f"Unsupported provider '{provider}'. Use 'gcp' or 'aws'.",
            "projects": [],
        }

    if cloud_provider == CloudProvider.GCP:
        command = ["gcloud", "projects", "list", "--format=json"]
    elif cloud_provider == CloudProvider.AWS:
        command = ["aws", "organizations", "list-accounts", "--output", "json"]
    else:
        return {
            "success": False,
            "error": f"Discovery not supported for provider '{provider}'.",
            "projects": [],
        }

    try:
        return_code, stdout, stderr = await connector.execute(command, timeout=60)
    except CLIError as e:
        logger.error("Failed to list projects for %s: %s", provider, e)
        return {
            "success": False,
            "error": str(e),
            "projects": [],
        }

    if return_code != 0:
        error_msg = stderr.strip() if stderr.strip() else f"Command exited with code {return_code}"
        logger.warning("Project listing failed for %s: %s", provider, error_msg)
        return {
            "success": False,
            "error": error_msg,
            "projects": [],
        }

    # Parse provider-specific output
    if cloud_provider == CloudProvider.GCP:
        projects = _parse_gcp_projects(stdout)
    else:
        projects = _parse_aws_accounts(stdout)

    logger.info("Discovered %d projects for provider %s", len(projects), provider)

    return {
        "success": True,
        "provider": provider,
        "projects": projects,
        "count": len(projects),
    }


@tool
async def scan_services(provider: str, project_id: str) -> dict[str, Any]:
    """Scan all active services in a selected project.

    Executes provider-specific CLI commands to discover all enabled/active
    services within the specified project, then groups them by category.

    Args:
        provider: The cloud provider ('gcp' or 'aws').
        project_id: The project ID or account ID to scan.

    Returns:
        A dict with 'success' (bool), 'services' list grouped by category,
        'total_count', and 'by_category' summary, or 'error' on failure.
    """
    connector: CLIConnector = get_connector()

    try:
        cloud_provider = CloudProvider(provider.strip().lower())
    except ValueError:
        return {
            "success": False,
            "error": f"Unsupported provider '{provider}'. Use 'gcp' or 'aws'.",
            "services": [],
        }

    if not project_id or not project_id.strip():
        return {
            "success": False,
            "error": "project_id is required for service scanning.",
            "services": [],
        }

    project_id = project_id.strip()

    # Build provider-specific scan command
    if cloud_provider == CloudProvider.GCP:
        command = [
            "gcloud", "services", "list",
            f"--project={project_id}",
            "--enabled",
            "--format=json",
        ]
    elif cloud_provider == CloudProvider.AWS:
        command = [
            "aws", "resourcegroupstaggingapi", "get-resources",
            "--region", "us-east-1",
            "--output", "json",
        ]
    else:
        return {
            "success": False,
            "error": f"Service scanning not supported for provider '{provider}'.",
            "services": [],
        }

    try:
        return_code, stdout, stderr = await connector.execute(command, timeout=120)
    except CLIError as e:
        logger.error("Failed to scan services for %s/%s: %s", provider, project_id, e)
        return {
            "success": False,
            "error": str(e),
            "services": [],
        }

    if return_code != 0:
        error_msg = stderr.strip() if stderr.strip() else f"Command exited with code {return_code}"
        logger.warning("Service scan failed for %s/%s: %s", provider, project_id, error_msg)
        return {
            "success": False,
            "error": error_msg,
            "services": [],
        }

    # Parse provider-specific output
    if cloud_provider == CloudProvider.GCP:
        services = _parse_gcp_services(stdout, project_id)
    else:
        services = _parse_aws_resources(stdout)

    # Group by category for the summary
    by_category: dict[str, int] = {}
    for svc in services:
        cat = svc["category"]
        by_category[cat] = by_category.get(cat, 0) + 1

    logger.info(
        "Discovered %d services in %s/%s: %s",
        len(services), provider, project_id, by_category,
    )

    return {
        "success": True,
        "provider": provider,
        "project_id": project_id,
        "services": services,
        "total_count": len(services),
        "by_category": by_category,
    }


@tool
async def get_service_details(
    provider: str, project_id: str, service_id: str
) -> dict[str, Any]:
    """Get detailed information about a specific service.

    Retrieves additional metadata for a single service, useful when the user
    requests more information or when resolving "something's missing" feedback.

    Args:
        provider: The cloud provider ('gcp' or 'aws').
        project_id: The project ID or account ID.
        service_id: The service identifier to get details for.

    Returns:
        A dict with 'success' (bool) and detailed service information,
        or 'error' on failure.
    """
    connector: CLIConnector = get_connector()

    try:
        cloud_provider = CloudProvider(provider.strip().lower())
    except ValueError:
        return {
            "success": False,
            "error": f"Unsupported provider '{provider}'. Use 'gcp' or 'aws'.",
        }

    if not project_id or not service_id:
        return {
            "success": False,
            "error": "Both project_id and service_id are required.",
        }

    project_id = project_id.strip()
    service_id = service_id.strip()

    # Build provider-specific detail command
    if cloud_provider == CloudProvider.GCP:
        command = [
            "gcloud", "services", "describe", service_id,
            f"--project={project_id}",
            "--format=json",
        ]
    elif cloud_provider == CloudProvider.AWS:
        # AWS: use describe on specific resource via ARN
        command = [
            "aws", "resourcegroupstaggingapi", "get-resources",
            "--resource-arn-list", service_id,
            "--output", "json",
        ]
    else:
        return {
            "success": False,
            "error": f"Service details not supported for provider '{provider}'.",
        }

    try:
        return_code, stdout, stderr = await connector.execute(command, timeout=60)
    except CLIError as e:
        logger.error(
            "Failed to get details for %s/%s/%s: %s",
            provider, project_id, service_id, e,
        )
        return {
            "success": False,
            "error": str(e),
        }

    if return_code != 0:
        error_msg = stderr.strip() if stderr.strip() else f"Command exited with code {return_code}"
        return {
            "success": False,
            "error": error_msg,
            "service_id": service_id,
        }

    # Parse the JSON response
    try:
        details = json.loads(stdout)
    except (json.JSONDecodeError, TypeError):
        return {
            "success": False,
            "error": "Failed to parse service details response.",
            "raw_output": stdout[:500],
        }

    return {
        "success": True,
        "provider": provider,
        "project_id": project_id,
        "service_id": service_id,
        "details": details,
    }
