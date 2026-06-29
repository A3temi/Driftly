"""Node functions for the Discovery sub-graph.

Each function represents a node in the LangGraph sub-graph. Nodes handle
project listing, service scanning, result presentation, and the
"something's missing" clarification loop.

Requirements: 2.1, 2.2, 2.3, 2.4
"""

import logging
from typing import Any

from langchain_core.messages import AIMessage, HumanMessage

from agent.shared.models import CloudProvider, ServiceCategory, ServiceInfo, ServiceStatus
from agent.tools.cli import CLIConnector, get_connector

from .state import DiscoveryState
from .tools import list_projects, scan_services

logger = logging.getLogger(__name__)


async def discover_projects(state: DiscoveryState) -> dict[str, Any]:
    """List all accessible projects from the authenticated source cloud CLI.

    Invokes the list_projects tool and formats results into a user-facing
    message with project options for selection.

    Args:
        state: The current discovery state.

    Returns:
        State update dict with projects list and an AIMessage presenting options.
    """
    provider = state["provider"]

    result = await list_projects.ainvoke({"provider": provider})

    if not result["success"]:
        error_msg = result.get("error", "Unknown error listing projects.")
        logger.error("Project discovery failed: %s", error_msg)
        message = AIMessage(
            content=(
                f"## Project Discovery Failed\n\n"
                f"I wasn't able to retrieve your projects from {provider.upper()}.\n\n"
                f"**Error:** {error_msg}\n\n"
                f"Please verify your CLI authentication and try again."
            )
        )
        return {
            "messages": [message],
            "projects": [],
            "error": error_msg,
        }

    projects = result["projects"]

    if not projects:
        message = AIMessage(
            content=(
                f"## No Projects Found\n\n"
                f"I didn't find any accessible projects in your {provider.upper()} account.\n\n"
                f"This could mean:\n"
                f"- The authenticated identity doesn't have project access\n"
                f"- There are no active projects in this account\n\n"
                f"Please check your permissions and try again."
            )
        )
        return {
            "messages": [message],
            "projects": [],
            "error": "No projects found.",
        }

    # Format the project list for the user
    lines = [
        f"## Available Projects ({len(projects)} found)\n",
        "Please select a project to scan for services:\n",
    ]

    for i, proj in enumerate(projects, 1):
        status_icon = "✓" if proj.get("status") in ("ACTIVE", "ACTIVE") else "○"
        lines.append(
            f"{i}. {status_icon} **{proj['name']}** (`{proj['id']}`) — {proj.get('status', 'UNKNOWN')}"
        )

    lines.append("\nWhich project would you like me to scan?")

    message = AIMessage(content="\n".join(lines))

    logger.info("Presented %d projects to user for selection", len(projects))

    return {
        "messages": [message],
        "projects": projects,
        "error": None,
    }


def await_selection(state: DiscoveryState) -> dict[str, Any]:
    """Process the user's project selection from the conversation.

    Examines the latest human message to identify which project was selected.
    Supports selection by project ID, project name, or numeric index.

    Args:
        state: The current discovery state with projects and messages.

    Returns:
        State update dict with selected_project set, or error if invalid.
    """
    projects = state.get("projects", [])
    messages = state.get("messages", [])

    # Find the latest human message
    user_input = ""
    for msg in reversed(messages):
        if isinstance(msg, HumanMessage):
            user_input = msg.content.strip()
            break

    if not user_input:
        return {
            "error": "No project selection received.",
            "selected_project": None,
        }

    if not projects:
        return {
            "error": "No projects available for selection.",
            "selected_project": None,
        }

    selected_project: str | None = None

    # Try matching by numeric index (1-based)
    try:
        index = int(user_input) - 1
        if 0 <= index < len(projects):
            selected_project = projects[index]["id"]
    except ValueError:
        pass

    # Try matching by project ID (exact or partial)
    if not selected_project:
        for proj in projects:
            if user_input.lower() == proj["id"].lower():
                selected_project = proj["id"]
                break
            if user_input.lower() in proj["id"].lower():
                selected_project = proj["id"]
                break

    # Try matching by project name
    if not selected_project:
        for proj in projects:
            if user_input.lower() in proj.get("name", "").lower():
                selected_project = proj["id"]
                break

    if not selected_project:
        message = AIMessage(
            content=(
                f"I couldn't match \"{user_input}\" to any of your projects. "
                f"Please provide the project ID, name, or number from the list above."
            )
        )
        return {
            "messages": [message],
            "selected_project": None,
            "error": f"No project matched input: {user_input}",
        }

    # Find the project name for the confirmation message
    project_name = selected_project
    for proj in projects:
        if proj["id"] == selected_project:
            project_name = proj.get("name", selected_project)
            break

    message = AIMessage(
        content=f"Selected project: **{project_name}** (`{selected_project}`). Scanning services..."
    )

    logger.info("User selected project: %s", selected_project)

    return {
        "messages": [message],
        "selected_project": selected_project,
        "error": None,
    }


async def scan_project_services(state: DiscoveryState) -> dict[str, Any]:
    """Scan all active services in the selected project.

    Invokes the scan_services tool and converts results into ServiceInfo
    objects stored in the discovery state.

    Args:
        state: The current discovery state with selected_project set.

    Returns:
        State update dict with discovered_services populated.
    """
    provider = state["provider"]
    project_id = state.get("selected_project")

    if not project_id:
        message = AIMessage(content="No project selected. Please select a project first.")
        return {
            "messages": [message],
            "discovered_services": [],
            "error": "No project selected for scanning.",
        }

    result = await scan_services.ainvoke({
        "provider": provider,
        "project_id": project_id,
    })

    if not result["success"]:
        error_msg = result.get("error", "Unknown error scanning services.")
        logger.error("Service scan failed for %s: %s", project_id, error_msg)
        message = AIMessage(
            content=(
                f"## Service Scan Failed\n\n"
                f"I encountered an error scanning project `{project_id}`.\n\n"
                f"**Error:** {error_msg}\n\n"
                f"This might be a permissions issue. Please check that your "
                f"authenticated identity has the required access."
            )
        )
        return {
            "messages": [message],
            "discovered_services": [],
            "error": error_msg,
        }

    raw_services = result.get("services", [])

    # Convert raw dicts to ServiceInfo objects
    discovered: list[ServiceInfo] = []
    for svc in raw_services:
        try:
            service_info = ServiceInfo(
                id=svc["id"],
                name=svc["name"],
                type=svc["type"],
                category=ServiceCategory(svc["category"]),
                region=svc["region"],
                resource_id=svc["resource_id"],
                status=ServiceStatus(svc["status"]),
            )
            discovered.append(service_info)
        except (KeyError, ValueError) as e:
            logger.warning("Skipping malformed service entry: %s — %s", svc, e)
            continue

    logger.info("Scan complete: %d services discovered in %s", len(discovered), project_id)

    return {
        "discovered_services": discovered,
        "error": None,
    }


def present_services(state: DiscoveryState) -> dict[str, Any]:
    """Present discovered services to the user grouped by category.

    Formats the discovered services into a readable summary organized by
    service category, and asks the user to confirm completeness.

    Args:
        state: The current discovery state with discovered_services populated.

    Returns:
        State update dict with an AIMessage presenting the findings.
    """
    services = state.get("discovered_services", [])
    project_id = state.get("selected_project", "unknown")

    if not services:
        message = AIMessage(
            content=(
                f"## No Active Services Found\n\n"
                f"The scan of project `{project_id}` returned no active services.\n\n"
                f"This could mean:\n"
                f"- The project has no enabled services\n"
                f"- The scan command lacks sufficient permissions\n\n"
                f"Is this expected, or should I try a different approach?"
            )
        )
        return {"messages": [message]}

    # Group services by category
    by_category: dict[str, list[ServiceInfo]] = {}
    for svc in services:
        cat = svc.category.value
        if cat not in by_category:
            by_category[cat] = []
        by_category[cat].append(svc)

    # Build the presentation
    lines = [
        f"## Discovered Services — `{project_id}`\n",
        f"**Total: {len(services)} services** across {len(by_category)} categories\n",
    ]

    # Display order for categories
    category_order = [
        ServiceCategory.COMPUTE.value,
        ServiceCategory.STORAGE.value,
        ServiceCategory.DATABASE.value,
        ServiceCategory.NETWORKING.value,
        ServiceCategory.SERVERLESS.value,
        ServiceCategory.CONTAINER.value,
    ]

    for cat_value in category_order:
        cat_services = by_category.get(cat_value, [])
        if not cat_services:
            continue

        lines.append(f"\n### {cat_value.capitalize()} ({len(cat_services)})")
        lines.append("| Service | Type | Region | Status |")
        lines.append("|---------|------|--------|--------|")

        for svc in cat_services:
            status_icon = "✓" if svc.status == ServiceStatus.ACTIVE else "○"
            lines.append(
                f"| {svc.name} | {svc.type} | {svc.region} | {status_icon} {svc.status.value} |"
            )

    lines.append("\n---")
    lines.append(
        "**Does this look complete?** Please confirm these are all the services "
        "you want to include in the migration, or let me know if something's missing."
    )

    message = AIMessage(content="\n".join(lines))

    return {"messages": [message]}


def handle_confirmation(state: DiscoveryState) -> dict[str, Any]:
    """Process the user's confirmation or "something's missing" response.

    Examines the latest human message to determine if the user confirms
    the services list or requests changes.

    Args:
        state: The current discovery state.

    Returns:
        State update dict with services_confirmed flag set accordingly.
    """
    messages = state.get("messages", [])

    # Find the latest human message
    user_input = ""
    for msg in reversed(messages):
        if isinstance(msg, HumanMessage):
            user_input = msg.content.strip().lower()
            break

    if not user_input:
        return {"services_confirmed": False}

    # Check for positive confirmation signals
    confirm_signals = [
        "yes", "confirm", "looks good", "correct", "complete",
        "that's all", "thats all", "all good", "proceed", "continue",
        "lgtm", "approved", "ok", "okay",
    ]

    for signal in confirm_signals:
        if signal in user_input:
            message = AIMessage(
                content=(
                    "## Services Confirmed ✓\n\n"
                    "Great! I've locked in the discovered services for migration planning. "
                    "Moving on to the next phase."
                )
            )
            logger.info("User confirmed discovered services")
            return {
                "messages": [message],
                "services_confirmed": True,
            }

    # User indicated something is missing — provide clarification prompt
    message = AIMessage(
        content=(
            "I understand something might be missing. Could you tell me:\n\n"
            "1. **What type of service** are you expecting? (e.g., database, storage, compute)\n"
            "2. **Which region** should I look in?\n"
            "3. **Service name** or identifier if you know it?\n\n"
            "I'll re-scan with this information to find the missing service."
        )
    )

    logger.info("User flagged missing services, entering clarification loop")

    return {
        "messages": [message],
        "services_confirmed": False,
    }


async def handle_missing(state: DiscoveryState) -> dict[str, Any]:
    """Handle the 'something's missing' clarification flow.

    When the user provides details about a missing service, this node
    attempts to retrieve additional service information and adds it to
    the discovered services list.

    Args:
        state: The current discovery state with user clarification.

    Returns:
        State update dict with updated services and a re-presentation prompt.
    """
    provider = state["provider"]
    project_id = state.get("selected_project", "")
    messages = state.get("messages", [])
    current_services = list(state.get("discovered_services", []))

    # Find the latest human message with clarification details
    user_input = ""
    for msg in reversed(messages):
        if isinstance(msg, HumanMessage):
            user_input = msg.content.strip()
            break

    if not user_input or not project_id:
        message = AIMessage(
            content="I need more details about what's missing. Please describe the service you're looking for."
        )
        return {"messages": [message]}

    # Re-scan the project to pick up anything that might have been missed
    result = await scan_services.ainvoke({
        "provider": provider,
        "project_id": project_id,
    })

    if result["success"]:
        raw_services = result.get("services", [])
        existing_ids = {svc.id for svc in current_services}

        new_services_found = 0
        for svc in raw_services:
            if svc["id"] not in existing_ids:
                try:
                    service_info = ServiceInfo(
                        id=svc["id"],
                        name=svc["name"],
                        type=svc["type"],
                        category=ServiceCategory(svc["category"]),
                        region=svc["region"],
                        resource_id=svc["resource_id"],
                        status=ServiceStatus(svc["status"]),
                    )
                    current_services.append(service_info)
                    new_services_found += 1
                except (KeyError, ValueError):
                    continue

        if new_services_found > 0:
            message = AIMessage(
                content=(
                    f"I re-scanned and found **{new_services_found} additional service(s)**. "
                    f"The updated list now has {len(current_services)} services total. "
                    f"Let me present the updated view."
                )
            )
        else:
            message = AIMessage(
                content=(
                    f"I re-scanned the project but didn't find additional services beyond "
                    f"the {len(current_services)} already discovered.\n\n"
                    f"If you know the specific service name or API, I can look it up directly. "
                    f"Otherwise, the service might not be enabled in this project or may "
                    f"require different permissions to discover."
                )
            )
    else:
        message = AIMessage(
            content=(
                f"I encountered an issue re-scanning the project: {result.get('error', 'Unknown error')}.\n\n"
                f"Would you like to manually specify the service to add, or should I retry?"
            )
        )

    return {
        "messages": [message],
        "discovered_services": current_services,
    }
