"""Node functions for the CLI authentication sub-graph.

Each function represents a node in the LangGraph sub-graph. Nodes inspect
and mutate CLIAgentState as they verify CLI installation and authentication
for both the source and target cloud providers.

Requirements: 1.1, 1.2, 1.3, 1.4, 1.5
"""

import logging
from typing import Any

from langchain_core.messages import AIMessage

from agent.shared.models import CloudProvider
from agent.tools.cli import (
    AUTH_COMMANDS,
    CLI_BINARIES,
    INSTALL_URLS,
    CLIConnector,
    get_connector,
)

from .state import CLIAgentState

logger = logging.getLogger(__name__)


def _get_cloud_provider(provider_str: str) -> CloudProvider:
    """Parse a provider string into a CloudProvider enum.

    Args:
        provider_str: One of 'gcp', 'aws', or 'alibaba'.

    Returns:
        The corresponding CloudProvider enum value.

    Raises:
        ValueError: If the provider string is not recognized.
    """
    normalized = provider_str.strip().lower()
    return CloudProvider(normalized)


def check_installed(state: CLIAgentState) -> dict[str, Any]:
    """Check if both source and target CLI binaries are installed.

    Verifies that the CLI binary for the source provider (gcloud or aws)
    and the target provider (aliyun) are available in the system PATH.

    Args:
        state: The current CLI agent state.

    Returns:
        State update dict with source_cli_installed, target_cli_installed,
        and error if either is missing.
    """
    connector: CLIConnector = get_connector()
    provider_str = state["provider"]
    target_str = state["target_provider"]

    try:
        source_provider = _get_cloud_provider(provider_str)
        target_provider = _get_cloud_provider(target_str)
    except ValueError as e:
        logger.error("Invalid provider specified: %s", e)
        return {
            "source_cli_installed": False,
            "target_cli_installed": False,
            "error": f"Invalid provider: {e}",
        }

    source_installed = connector.check_installed(source_provider)
    target_installed = connector.check_installed(target_provider)

    logger.info(
        "CLI installation check — source (%s): %s, target (%s): %s",
        provider_str,
        source_installed,
        target_str,
        target_installed,
    )

    update: dict[str, Any] = {
        "source_cli_installed": source_installed,
        "target_cli_installed": target_installed,
    }

    # Build error message if anything is missing
    missing_parts: list[str] = []
    if not source_installed:
        binary = CLI_BINARIES[source_provider]
        url = INSTALL_URLS[source_provider]
        missing_parts.append(
            f"Source CLI '{binary}' not found. Install: {url}"
        )
    if not target_installed:
        binary = CLI_BINARIES[target_provider]
        url = INSTALL_URLS[target_provider]
        missing_parts.append(
            f"Target CLI '{binary}' not found. Install: {url}"
        )

    if missing_parts:
        update["error"] = " | ".join(missing_parts)

    return update


def report_missing(state: CLIAgentState) -> dict[str, Any]:
    """Report that one or more CLI tools are not installed.

    Generates a user-facing message explaining which CLIs are missing
    and how to install them.

    Args:
        state: The current CLI agent state.

    Returns:
        State update dict with an AIMessage describing the missing CLIs.
    """
    provider_str = state["provider"]
    target_str = state["target_provider"]
    source_installed = state.get("source_cli_installed", False)
    target_installed = state.get("target_cli_installed", False)

    lines: list[str] = ["## CLI Installation Status\n"]

    try:
        source_provider = _get_cloud_provider(provider_str)
        source_binary = CLI_BINARIES[source_provider]
        source_url = INSTALL_URLS[source_provider]
    except ValueError:
        source_binary = provider_str
        source_url = ""

    try:
        target_provider = _get_cloud_provider(target_str)
        target_binary = CLI_BINARIES[target_provider]
        target_url = INSTALL_URLS[target_provider]
    except ValueError:
        target_binary = target_str
        target_url = ""

    if source_installed:
        lines.append(f"✓ Source CLI `{source_binary}` is installed.")
    else:
        lines.append(f"✗ Source CLI `{source_binary}` is **not installed**.")
        lines.append(f"  Install it from: {source_url}")

    if target_installed:
        lines.append(f"✓ Target CLI `{target_binary}` is installed.")
    else:
        lines.append(f"✗ Target CLI `{target_binary}` is **not installed**.")
        lines.append(f"  Install it from: {target_url}")

    lines.append(
        "\nPlease install the missing CLI tool(s) and re-run the connection check."
    )

    message = AIMessage(content="\n".join(lines))
    return {"messages": [message]}


async def verify_auth(state: CLIAgentState) -> dict[str, Any]:
    """Verify authentication for both source and target CLIs.

    Runs identity check commands with a 30-second timeout for each provider.
    Only called when both CLIs are confirmed installed.

    Args:
        state: The current CLI agent state.

    Returns:
        State update dict with authentication status and identity strings
        for both providers, or error details on failure.
    """
    connector: CLIConnector = get_connector()
    provider_str = state["provider"]
    target_str = state["target_provider"]

    source_provider = _get_cloud_provider(provider_str)
    target_provider = _get_cloud_provider(target_str)

    # Verify source authentication
    source_success, source_identity_or_error = await connector.check_auth(
        source_provider, timeout=30
    )

    # Verify target authentication
    target_success, target_identity_or_error = await connector.check_auth(
        target_provider, timeout=30
    )

    logger.info(
        "Auth verification — source (%s): %s, target (%s): %s",
        provider_str,
        source_success,
        target_str,
        target_success,
    )

    update: dict[str, Any] = {
        "source_cli_authenticated": source_success,
        "target_cli_authenticated": target_success,
        "source_identity": source_identity_or_error if source_success else "",
        "target_identity": target_identity_or_error if target_success else "",
    }

    # Store connection on success
    if source_success:
        connector.store_connection(source_provider, source_identity_or_error)
    if target_success:
        connector.store_connection(target_provider, target_identity_or_error)

    # Build error if either auth failed
    errors: list[str] = []
    if not source_success:
        errors.append(f"Source ({provider_str}): {source_identity_or_error}")
    if not target_success:
        errors.append(f"Target ({target_str}): {target_identity_or_error}")

    if errors:
        update["error"] = " | ".join(errors)

    return update


def report_auth_failure(state: CLIAgentState) -> dict[str, Any]:
    """Report authentication failure with remediation instructions.

    Generates a user-facing message explaining which CLIs failed authentication
    and what commands to run to fix it.

    Args:
        state: The current CLI agent state.

    Returns:
        State update dict with an AIMessage describing the auth failures.
    """
    provider_str = state["provider"]
    target_str = state["target_provider"]
    source_authenticated = state.get("source_cli_authenticated", False)
    target_authenticated = state.get("target_cli_authenticated", False)
    error = state.get("error", "")

    lines: list[str] = ["## CLI Authentication Status\n"]

    try:
        source_provider = _get_cloud_provider(provider_str)
        source_cmd = AUTH_COMMANDS[source_provider]
        source_binary = CLI_BINARIES[source_provider]
    except ValueError:
        source_cmd = f"{provider_str} auth login"
        source_binary = provider_str

    try:
        target_provider = _get_cloud_provider(target_str)
        target_cmd = AUTH_COMMANDS[target_provider]
        target_binary = CLI_BINARIES[target_provider]
    except ValueError:
        target_cmd = f"{target_str} configure"
        target_binary = target_str

    if source_authenticated:
        lines.append(
            f"✓ Source `{source_binary}` authenticated as: "
            f"`{state.get('source_identity', 'unknown')}`"
        )
    else:
        lines.append(f"✗ Source `{source_binary}` authentication **failed**.")
        lines.append(f"  Run: `{source_cmd}`")

    if target_authenticated:
        lines.append(
            f"✓ Target `{target_binary}` authenticated as: "
            f"`{state.get('target_identity', 'unknown')}`"
        )
    else:
        lines.append(f"✗ Target `{target_binary}` authentication **failed**.")
        lines.append(f"  Run: `{target_cmd}`")

    if error:
        lines.append(f"\n**Error details:** {error}")

    lines.append(
        "\nPlease authenticate and re-run the connection check."
    )

    message = AIMessage(content="\n".join(lines))
    return {"messages": [message]}


def store_success(state: CLIAgentState) -> dict[str, Any]:
    """Store successful connection status and report to the user.

    Called when both source and target CLIs are installed and authenticated.
    Generates a confirmation message with both identities.

    Args:
        state: The current CLI agent state.

    Returns:
        State update dict with a success AIMessage and cleared error field.
    """
    provider_str = state["provider"]
    target_str = state["target_provider"]
    source_identity = state.get("source_identity", "unknown")
    target_identity = state.get("target_identity", "unknown")

    try:
        source_provider = _get_cloud_provider(provider_str)
        source_binary = CLI_BINARIES[source_provider]
    except ValueError:
        source_binary = provider_str

    try:
        target_provider = _get_cloud_provider(target_str)
        target_binary = CLI_BINARIES[target_provider]
    except ValueError:
        target_binary = target_str

    lines: list[str] = [
        "## CLI Connection Verified ✓\n",
        f"✓ Source `{source_binary}` → `{source_identity}`",
        f"✓ Target `{target_binary}` → `{target_identity}`",
        "\nBoth cloud CLIs are connected and ready for migration.",
    ]

    message = AIMessage(content="\n".join(lines))
    return {"messages": [message], "error": None}
