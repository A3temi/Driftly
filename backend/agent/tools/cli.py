"""CLI tools for interacting with GCP, AWS, and Alibaba Cloud CLIs.

Provides the CLIConnector class that manages CLI tool verification,
authentication checking, and command execution with timeouts.

Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.8
"""

import asyncio
import shutil
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional

from langchain_core.tools import tool

from agent.shared.exceptions import CLIError
from agent.shared.models import CLIStatus, CloudProvider, ConnectionStatus


# CLI binary names per provider
CLI_BINARIES: dict[CloudProvider, str] = {
    CloudProvider.GCP: "gcloud",
    CloudProvider.AWS: "aws",
    CloudProvider.ALIBABA: "aliyun",
}

# Identity check commands (read-only, non-destructive)
AUTH_CHECK_COMMANDS: dict[CloudProvider, list[str]] = {
    CloudProvider.GCP: ["gcloud", "auth", "list", "--format=json"],
    CloudProvider.AWS: ["aws", "sts", "get-caller-identity"],
    CloudProvider.ALIBABA: ["aliyun", "sts", "GetCallerIdentity"],
}

# Installation instruction URLs
INSTALL_URLS: dict[CloudProvider, str] = {
    CloudProvider.GCP: "https://cloud.google.com/sdk/docs/install",
    CloudProvider.AWS: "https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html",
    CloudProvider.ALIBABA: "https://www.alibabacloud.com/help/en/cli/install",
}

# Authentication commands to show user
AUTH_COMMANDS: dict[CloudProvider, str] = {
    CloudProvider.GCP: "gcloud auth login",
    CloudProvider.AWS: "aws configure",
    CloudProvider.ALIBABA: "aliyun configure",
}


@dataclass
class CLIConnector:
    """Manages CLI tool verification, authentication, and command execution.

    Tracks connection status per provider, enforces timeouts on identity checks,
    and implements staleness-based re-authentication logic (10-minute threshold).
    """

    _connections: dict[str, ConnectionStatus] = field(default_factory=dict)
    _last_verified: dict[str, float] = field(default_factory=dict)
    _reauth_threshold: int = 600  # 10 minutes in seconds

    def check_installed(self, provider: CloudProvider) -> bool:
        """Check if the CLI binary is available in the system PATH.

        Args:
            provider: The cloud provider to check CLI installation for.

        Returns:
            True if the binary is found in PATH, False otherwise.
        """
        binary = CLI_BINARIES[provider]
        return shutil.which(binary) is not None

    async def check_auth(
        self, provider: CloudProvider, timeout: int = 30
    ) -> tuple[bool, str]:
        """Run the identity check command with a timeout.

        Executes the provider-specific read-only identity command to verify
        that the user is authenticated. Uses a 30-second default timeout.

        Args:
            provider: The cloud provider to check authentication for.
            timeout: Maximum seconds to wait for the identity check (default 30).

        Returns:
            A tuple of (success, identity_or_error) where success indicates
            whether authentication is valid, and the second element is either
            the authenticated identity string or an error message.

        Raises:
            CLIError: If the command times out (wraps asyncio.TimeoutError).
        """
        command = AUTH_CHECK_COMMANDS[provider]

        try:
            return_code, stdout, stderr = await self.execute(command, timeout=timeout)
        except CLIError as e:
            if "timed out" in str(e):
                return False, (
                    f"Identity check timed out after {timeout}s. "
                    f"Please verify network access to {provider.value} services."
                )
            return False, str(e)

        if return_code == 0 and stdout.strip():
            identity = stdout.strip()
            # Update last verified timestamp on success
            self._last_verified[provider.value] = time.time()
            return True, identity
        else:
            error_msg = stderr.strip() if stderr.strip() else "Authentication failed"
            return False, error_msg

    async def execute(
        self, command: list[str], timeout: int = 60
    ) -> tuple[int, str, str]:
        """Execute a CLI command as an async subprocess.

        Args:
            command: The command and arguments to execute as a list of strings.
            timeout: Maximum seconds to wait for the command to complete (default 60).

        Returns:
            A tuple of (return_code, stdout, stderr).

        Raises:
            CLIError: If the command times out or cannot be executed.
        """
        try:
            process = await asyncio.create_subprocess_exec(
                *command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )

            stdout_bytes, stderr_bytes = await asyncio.wait_for(
                process.communicate(), timeout=timeout
            )

            return (
                process.returncode or 0,
                stdout_bytes.decode("utf-8", errors="replace"),
                stderr_bytes.decode("utf-8", errors="replace"),
            )

        except asyncio.TimeoutError:
            # Kill the process if it's still running
            try:
                process.kill()  # type: ignore[possibly-undefined]
                await process.wait()  # type: ignore[possibly-undefined]
            except (ProcessLookupError, OSError):
                pass
            raise CLIError(
                f"Command timed out after {timeout}s: {' '.join(command)}",
                provider=None,
            )
        except FileNotFoundError:
            raise CLIError(
                f"Command not found: {command[0]}",
                provider=None,
            )
        except OSError as e:
            raise CLIError(
                f"Failed to execute command: {e}",
                provider=None,
            )

    def should_reauth(self, provider: CloudProvider) -> bool:
        """Check if re-authentication is needed based on time elapsed.

        Returns True if more than 10 minutes (600 seconds) have elapsed
        since the last successful authentication verification.

        Args:
            provider: The cloud provider to check staleness for.

        Returns:
            True if re-authentication is needed, False otherwise.
        """
        last = self._last_verified.get(provider.value, 0)
        return (time.time() - last) > self._reauth_threshold

    def get_connection_status(self, provider: CloudProvider) -> Optional[ConnectionStatus]:
        """Get the stored connection status for a provider.

        Args:
            provider: The cloud provider to retrieve status for.

        Returns:
            The ConnectionStatus if one has been stored, None otherwise.
        """
        return self._connections.get(provider.value)

    def store_connection(self, provider: CloudProvider, identity: str) -> None:
        """Store a successful connection status for a provider.

        Records the provider name, authenticated identity, and current timestamp.

        Args:
            provider: The cloud provider that was authenticated.
            identity: The authenticated identity string (e.g., user email, ARN).
        """
        now = datetime.now(timezone.utc)
        self._connections[provider.value] = ConnectionStatus(
            provider=provider,
            identity=identity,
            last_verified=now,
            status=CLIStatus.AUTHENTICATED,
        )
        self._last_verified[provider.value] = time.time()


# Module-level singleton connector instance used by tool functions
_connector = CLIConnector()


def get_connector() -> CLIConnector:
    """Get the module-level CLIConnector singleton.

    Returns:
        The shared CLIConnector instance.
    """
    return _connector


def set_connector(connector: CLIConnector) -> None:
    """Replace the module-level CLIConnector singleton (useful for testing).

    Args:
        connector: The CLIConnector instance to use.
    """
    global _connector
    _connector = connector


def _parse_provider(provider_str: str) -> CloudProvider:
    """Parse a provider string into a CloudProvider enum value.

    Args:
        provider_str: One of 'gcp', 'aws', or 'alibaba' (case-insensitive).

    Returns:
        The corresponding CloudProvider enum value.

    Raises:
        ValueError: If the provider string is not recognized.
    """
    normalized = provider_str.strip().lower()
    try:
        return CloudProvider(normalized)
    except ValueError:
        valid = ", ".join(p.value for p in CloudProvider)
        raise ValueError(
            f"Unknown provider '{provider_str}'. Valid providers: {valid}"
        )


@tool
def check_cli_installed(provider: str) -> dict:
    """Check if a cloud provider CLI is installed on the host machine.

    Verifies that the CLI binary (gcloud, aws, or aliyun) is accessible
    in the system PATH. If not found, returns installation instructions.

    Args:
        provider: The cloud provider name ('gcp', 'aws', or 'alibaba').

    Returns:
        A dict with 'installed' (bool), 'binary' name, and if not installed,
        'install_url' with a link to installation documentation.
    """
    try:
        cloud_provider = _parse_provider(provider)
    except ValueError as e:
        return {"installed": False, "error": str(e)}

    connector = get_connector()
    binary = CLI_BINARIES[cloud_provider]
    installed = connector.check_installed(cloud_provider)

    result: dict = {
        "installed": installed,
        "provider": cloud_provider.value,
        "binary": binary,
    }

    if not installed:
        result["install_url"] = INSTALL_URLS[cloud_provider]
        result["message"] = (
            f"The '{binary}' CLI is not installed or not found in PATH. "
            f"Please install it from: {INSTALL_URLS[cloud_provider]}"
        )

    return result


@tool
async def check_cli_auth(provider: str) -> dict:
    """Verify authentication status for a cloud provider CLI.

    Runs a read-only identity check command with a 30-second timeout.
    If authentication has been verified within the last 10 minutes and
    hasn't gone stale, returns the cached status.

    Args:
        provider: The cloud provider name ('gcp', 'aws', or 'alibaba').

    Returns:
        A dict with 'authenticated' (bool), 'identity' or 'error' message,
        and 'auth_command' if authentication is needed.
    """
    try:
        cloud_provider = _parse_provider(provider)
    except ValueError as e:
        return {"authenticated": False, "error": str(e)}

    connector = get_connector()

    # First check if CLI is installed
    if not connector.check_installed(cloud_provider):
        binary = CLI_BINARIES[cloud_provider]
        return {
            "authenticated": False,
            "provider": cloud_provider.value,
            "error": f"CLI '{binary}' is not installed.",
            "install_url": INSTALL_URLS[cloud_provider],
        }

    # Check if we have a recent valid connection (within 10 min)
    if not connector.should_reauth(cloud_provider):
        status = connector.get_connection_status(cloud_provider)
        if status and status.status == CLIStatus.AUTHENTICATED:
            return {
                "authenticated": True,
                "provider": cloud_provider.value,
                "identity": status.identity,
                "cached": True,
            }

    # Run the identity check with 30-second timeout
    success, identity_or_error = await connector.check_auth(
        cloud_provider, timeout=30
    )

    if success:
        connector.store_connection(cloud_provider, identity_or_error)
        return {
            "authenticated": True,
            "provider": cloud_provider.value,
            "identity": identity_or_error,
            "cached": False,
        }
    else:
        result: dict = {
            "authenticated": False,
            "provider": cloud_provider.value,
            "error": identity_or_error,
            "auth_command": AUTH_COMMANDS[cloud_provider],
        }
        # Distinguish timeout/network errors from auth failures
        if "timed out" in identity_or_error or "network" in identity_or_error.lower():
            result["error_type"] = "network"
            result["message"] = (
                "Could not verify authentication due to a connectivity issue. "
                "Please check your network access to the cloud provider."
            )
        else:
            result["error_type"] = "auth"
            result["message"] = (
                f"Authentication failed. Please run: {AUTH_COMMANDS[cloud_provider]}"
            )
        return result


@tool
async def execute_cli_command(command: str, timeout: int = 60) -> dict:
    """Execute a CLI command and return the output.

    Runs the given command string as a subprocess with the specified timeout.
    The command is split on whitespace for execution.

    Args:
        command: The full CLI command string to execute (e.g., 'gcloud projects list').
        timeout: Maximum seconds to wait for the command (default 60).

    Returns:
        A dict with 'success' (bool), 'return_code', 'stdout', 'stderr',
        and 'error' if the command failed or timed out.
    """
    if not command or not command.strip():
        return {"success": False, "error": "Empty command provided."}

    parts = command.strip().split()
    connector = get_connector()

    try:
        return_code, stdout, stderr = await connector.execute(parts, timeout=timeout)
        return {
            "success": return_code == 0,
            "return_code": return_code,
            "stdout": stdout,
            "stderr": stderr,
            "command": command,
        }
    except CLIError as e:
        return {
            "success": False,
            "error": str(e),
            "command": command,
        }
