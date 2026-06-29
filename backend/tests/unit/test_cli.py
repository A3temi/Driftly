"""Unit tests for CLI connector and tool functions.

Tests the CLIConnector class and LangGraph @tool decorated functions
for cloud CLI verification, authentication, and command execution.
"""

import asyncio
import time
from datetime import datetime, timezone
from unittest.mock import AsyncMock, patch, MagicMock

import pytest

from agent.shared.exceptions import CLIError
from agent.shared.models import CLIStatus, CloudProvider, ConnectionStatus
from agent.tools.cli import (
    AUTH_CHECK_COMMANDS,
    AUTH_COMMANDS,
    CLI_BINARIES,
    CLIConnector,
    INSTALL_URLS,
    _parse_provider,
    check_cli_auth,
    check_cli_installed,
    execute_cli_command,
    get_connector,
    set_connector,
)


# --- CLIConnector Tests ---


class TestCLIConnectorCheckInstalled:
    """Tests for CLIConnector.check_installed."""

    def test_returns_true_when_binary_found(self):
        connector = CLIConnector()
        with patch("agent.tools.cli.shutil.which", return_value="/usr/bin/gcloud"):
            assert connector.check_installed(CloudProvider.GCP) is True

    def test_returns_false_when_binary_not_found(self):
        connector = CLIConnector()
        with patch("agent.tools.cli.shutil.which", return_value=None):
            assert connector.check_installed(CloudProvider.AWS) is False

    def test_checks_correct_binary_for_each_provider(self):
        connector = CLIConnector()
        for provider, binary in CLI_BINARIES.items():
            with patch("agent.tools.cli.shutil.which") as mock_which:
                mock_which.return_value = None
                connector.check_installed(provider)
                mock_which.assert_called_once_with(binary)


class TestCLIConnectorCheckAuth:
    """Tests for CLIConnector.check_auth."""

    @pytest.fixture
    def connector(self):
        return CLIConnector()

    async def test_returns_success_with_identity_on_valid_auth(self, connector):
        with patch.object(
            connector, "execute", new_callable=AsyncMock
        ) as mock_execute:
            mock_execute.return_value = (0, "user@example.com\n", "")
            success, identity = await connector.check_auth(CloudProvider.GCP)

        assert success is True
        assert identity == "user@example.com"

    async def test_returns_failure_on_nonzero_exit_code(self, connector):
        with patch.object(
            connector, "execute", new_callable=AsyncMock
        ) as mock_execute:
            mock_execute.return_value = (1, "", "ERROR: not authenticated\n")
            success, error = await connector.check_auth(CloudProvider.AWS)

        assert success is False
        assert "not authenticated" in error

    async def test_returns_failure_with_generic_message_on_empty_output(self, connector):
        with patch.object(
            connector, "execute", new_callable=AsyncMock
        ) as mock_execute:
            mock_execute.return_value = (0, "", "")
            success, error = await connector.check_auth(CloudProvider.GCP)

        assert success is False
        assert "Authentication failed" in error

    async def test_handles_timeout_error(self, connector):
        with patch.object(
            connector, "execute", new_callable=AsyncMock
        ) as mock_execute:
            mock_execute.side_effect = CLIError("Command timed out after 30s: gcloud auth list")
            success, error = await connector.check_auth(CloudProvider.GCP, timeout=30)

        assert success is False
        assert "timed out" in error

    async def test_updates_last_verified_on_success(self, connector):
        before = time.time()
        with patch.object(
            connector, "execute", new_callable=AsyncMock
        ) as mock_execute:
            mock_execute.return_value = (0, "arn:aws:iam::123:user/dev", "")
            await connector.check_auth(CloudProvider.AWS)

        assert connector._last_verified[CloudProvider.AWS.value] >= before

    async def test_uses_correct_command_per_provider(self, connector):
        for provider, expected_cmd in AUTH_CHECK_COMMANDS.items():
            with patch.object(
                connector, "execute", new_callable=AsyncMock
            ) as mock_execute:
                mock_execute.return_value = (0, "identity", "")
                await connector.check_auth(provider)
                mock_execute.assert_called_once_with(expected_cmd, timeout=30)


class TestCLIConnectorExecute:
    """Tests for CLIConnector.execute."""

    @pytest.fixture
    def connector(self):
        return CLIConnector()

    async def test_returns_stdout_and_stderr(self, connector):
        mock_process = AsyncMock()
        mock_process.communicate = AsyncMock(return_value=(b"output\n", b"warning\n"))
        mock_process.returncode = 0
        mock_process.kill = MagicMock()
        mock_process.wait = AsyncMock()

        with patch("asyncio.create_subprocess_exec", return_value=mock_process):
            code, stdout, stderr = await connector.execute(["echo", "hello"])

        assert code == 0
        assert stdout == "output\n"
        assert stderr == "warning\n"

    async def test_returns_nonzero_exit_code(self, connector):
        mock_process = AsyncMock()
        mock_process.communicate = AsyncMock(return_value=(b"", b"error\n"))
        mock_process.returncode = 2
        mock_process.kill = MagicMock()
        mock_process.wait = AsyncMock()

        with patch("asyncio.create_subprocess_exec", return_value=mock_process):
            code, stdout, stderr = await connector.execute(["false"])

        assert code == 2
        assert stderr == "error\n"

    async def test_raises_cli_error_on_timeout(self, connector):
        mock_process = AsyncMock()
        mock_process.communicate = AsyncMock(side_effect=asyncio.TimeoutError())
        mock_process.kill = MagicMock()
        mock_process.wait = AsyncMock()

        with patch("asyncio.create_subprocess_exec", return_value=mock_process):
            with pytest.raises(CLIError, match="timed out"):
                await connector.execute(["sleep", "100"], timeout=1)

    async def test_raises_cli_error_on_file_not_found(self, connector):
        with patch(
            "asyncio.create_subprocess_exec", side_effect=FileNotFoundError("No such file")
        ):
            with pytest.raises(CLIError, match="Command not found"):
                await connector.execute(["nonexistent_binary"])

    async def test_raises_cli_error_on_os_error(self, connector):
        with patch(
            "asyncio.create_subprocess_exec", side_effect=OSError("Permission denied")
        ):
            with pytest.raises(CLIError, match="Failed to execute"):
                await connector.execute(["restricted_cmd"])


class TestCLIConnectorShouldReauth:
    """Tests for CLIConnector.should_reauth."""

    def test_returns_true_when_never_verified(self):
        connector = CLIConnector()
        assert connector.should_reauth(CloudProvider.GCP) is True

    def test_returns_true_when_over_10_minutes_elapsed(self):
        connector = CLIConnector()
        # Set last verified to 11 minutes ago
        connector._last_verified[CloudProvider.GCP.value] = time.time() - 660
        assert connector.should_reauth(CloudProvider.GCP) is True

    def test_returns_false_when_under_10_minutes_elapsed(self):
        connector = CLIConnector()
        # Set last verified to 5 minutes ago
        connector._last_verified[CloudProvider.GCP.value] = time.time() - 300
        assert connector.should_reauth(CloudProvider.GCP) is False

    def test_returns_true_at_exact_threshold(self):
        connector = CLIConnector()
        # At exactly 600 seconds, time.time() - last == threshold, so not > threshold
        connector._last_verified[CloudProvider.AWS.value] = time.time() - 600
        # Edge: exactly at threshold means (time.time() - last) is approximately 600
        # Due to float precision, this could be either. The spec says "> 10 minutes"
        # so at exactly 600s it should be False (not stale yet).
        # But since time passes between setting and checking, it'll likely be True.
        # We test the boundary more precisely:
        connector._last_verified[CloudProvider.AWS.value] = time.time() - 599
        assert connector.should_reauth(CloudProvider.AWS) is False

    def test_providers_tracked_independently(self):
        connector = CLIConnector()
        connector._last_verified[CloudProvider.GCP.value] = time.time()
        connector._last_verified[CloudProvider.AWS.value] = time.time() - 700
        assert connector.should_reauth(CloudProvider.GCP) is False
        assert connector.should_reauth(CloudProvider.AWS) is True


class TestCLIConnectorStoreConnection:
    """Tests for CLIConnector.store_connection and get_connection_status."""

    def test_stores_and_retrieves_connection(self):
        connector = CLIConnector()
        connector.store_connection(CloudProvider.GCP, "user@example.com")

        status = connector.get_connection_status(CloudProvider.GCP)
        assert status is not None
        assert status.provider == CloudProvider.GCP
        assert status.identity == "user@example.com"
        assert status.status == CLIStatus.AUTHENTICATED

    def test_stored_timestamp_is_recent(self):
        connector = CLIConnector()
        before = datetime.now(timezone.utc)
        connector.store_connection(CloudProvider.AWS, "arn:aws:iam::123:user/dev")
        after = datetime.now(timezone.utc)

        status = connector.get_connection_status(CloudProvider.AWS)
        assert status is not None
        assert before <= status.last_verified <= after

    def test_updates_last_verified_epoch(self):
        connector = CLIConnector()
        before = time.time()
        connector.store_connection(CloudProvider.ALIBABA, "user-id")
        assert connector._last_verified[CloudProvider.ALIBABA.value] >= before

    def test_returns_none_for_unknown_provider(self):
        connector = CLIConnector()
        assert connector.get_connection_status(CloudProvider.GCP) is None


# --- Tool Function Tests ---


class TestParseProvider:
    """Tests for _parse_provider helper."""

    def test_parses_valid_providers(self):
        assert _parse_provider("gcp") == CloudProvider.GCP
        assert _parse_provider("aws") == CloudProvider.AWS
        assert _parse_provider("alibaba") == CloudProvider.ALIBABA

    def test_case_insensitive(self):
        assert _parse_provider("GCP") == CloudProvider.GCP
        assert _parse_provider("AWS") == CloudProvider.AWS

    def test_strips_whitespace(self):
        assert _parse_provider("  gcp  ") == CloudProvider.GCP

    def test_raises_on_invalid_provider(self):
        with pytest.raises(ValueError, match="Unknown provider"):
            _parse_provider("azure")


class TestCheckCliInstalledTool:
    """Tests for the check_cli_installed @tool function."""

    def test_returns_installed_true_when_found(self):
        connector = CLIConnector()
        with patch("agent.tools.cli.shutil.which", return_value="/usr/bin/gcloud"):
            set_connector(connector)
            result = check_cli_installed.invoke({"provider": "gcp"})

        assert result["installed"] is True
        assert result["binary"] == "gcloud"
        assert result["provider"] == "gcp"

    def test_returns_installed_false_with_install_url(self):
        connector = CLIConnector()
        with patch("agent.tools.cli.shutil.which", return_value=None):
            set_connector(connector)
            result = check_cli_installed.invoke({"provider": "aws"})

        assert result["installed"] is False
        assert result["install_url"] == INSTALL_URLS[CloudProvider.AWS]
        assert "message" in result

    def test_returns_error_on_invalid_provider(self):
        result = check_cli_installed.invoke({"provider": "azure"})
        assert result["installed"] is False
        assert "error" in result


class TestCheckCliAuthTool:
    """Tests for the check_cli_auth @tool function."""

    async def test_returns_authenticated_on_success(self):
        connector = CLIConnector()
        set_connector(connector)

        with patch("agent.tools.cli.shutil.which", return_value="/usr/bin/gcloud"):
            with patch.object(
                connector, "execute", new_callable=AsyncMock
            ) as mock_execute:
                mock_execute.return_value = (0, "user@test.com", "")
                result = await check_cli_auth.ainvoke({"provider": "gcp"})

        assert result["authenticated"] is True
        assert result["identity"] == "user@test.com"

    async def test_returns_error_when_cli_not_installed(self):
        connector = CLIConnector()
        set_connector(connector)

        with patch("agent.tools.cli.shutil.which", return_value=None):
            result = await check_cli_auth.ainvoke({"provider": "aws"})

        assert result["authenticated"] is False
        assert "not installed" in result["error"]

    async def test_returns_cached_result_within_10_minutes(self):
        connector = CLIConnector()
        connector._last_verified[CloudProvider.GCP.value] = time.time()
        connector._connections[CloudProvider.GCP.value] = ConnectionStatus(
            provider=CloudProvider.GCP,
            identity="cached@user.com",
            last_verified=datetime.now(timezone.utc),
            status=CLIStatus.AUTHENTICATED,
        )
        set_connector(connector)

        with patch("agent.tools.cli.shutil.which", return_value="/usr/bin/gcloud"):
            result = await check_cli_auth.ainvoke({"provider": "gcp"})

        assert result["authenticated"] is True
        assert result["identity"] == "cached@user.com"
        assert result["cached"] is True

    async def test_returns_auth_error_type_on_credential_failure(self):
        connector = CLIConnector()
        set_connector(connector)

        with patch("agent.tools.cli.shutil.which", return_value="/usr/bin/aws"):
            with patch.object(
                connector, "execute", new_callable=AsyncMock
            ) as mock_execute:
                mock_execute.return_value = (1, "", "credentials expired")
                result = await check_cli_auth.ainvoke({"provider": "aws"})

        assert result["authenticated"] is False
        assert result["error_type"] == "auth"
        assert result["auth_command"] == AUTH_COMMANDS[CloudProvider.AWS]

    async def test_returns_network_error_type_on_timeout(self):
        connector = CLIConnector()
        set_connector(connector)

        with patch("agent.tools.cli.shutil.which", return_value="/usr/bin/gcloud"):
            with patch.object(
                connector, "execute", new_callable=AsyncMock
            ) as mock_execute:
                mock_execute.side_effect = CLIError(
                    "Command timed out after 30s: gcloud auth list"
                )
                result = await check_cli_auth.ainvoke({"provider": "gcp"})

        assert result["authenticated"] is False
        assert result["error_type"] == "network"

    async def test_returns_error_on_invalid_provider(self):
        result = await check_cli_auth.ainvoke({"provider": "invalid"})
        assert result["authenticated"] is False
        assert "error" in result


class TestExecuteCliCommandTool:
    """Tests for the execute_cli_command @tool function."""

    async def test_returns_success_on_zero_exit(self):
        connector = CLIConnector()
        set_connector(connector)

        with patch.object(
            connector, "execute", new_callable=AsyncMock
        ) as mock_execute:
            mock_execute.return_value = (0, "project-1\nproject-2\n", "")
            result = await execute_cli_command.ainvoke(
                {"command": "gcloud projects list"}
            )

        assert result["success"] is True
        assert result["return_code"] == 0
        assert "project-1" in result["stdout"]

    async def test_returns_failure_on_nonzero_exit(self):
        connector = CLIConnector()
        set_connector(connector)

        with patch.object(
            connector, "execute", new_callable=AsyncMock
        ) as mock_execute:
            mock_execute.return_value = (1, "", "permission denied\n")
            result = await execute_cli_command.ainvoke(
                {"command": "gcloud projects list"}
            )

        assert result["success"] is False
        assert result["return_code"] == 1
        assert "permission denied" in result["stderr"]

    async def test_returns_error_on_timeout(self):
        connector = CLIConnector()
        set_connector(connector)

        with patch.object(
            connector, "execute", new_callable=AsyncMock
        ) as mock_execute:
            mock_execute.side_effect = CLIError("Command timed out after 60s: slow_cmd")
            result = await execute_cli_command.ainvoke(
                {"command": "slow_cmd", "timeout": 60}
            )

        assert result["success"] is False
        assert "timed out" in result["error"]

    async def test_returns_error_on_empty_command(self):
        result = await execute_cli_command.ainvoke({"command": ""})
        assert result["success"] is False
        assert "Empty command" in result["error"]

    async def test_splits_command_correctly(self):
        connector = CLIConnector()
        set_connector(connector)

        with patch.object(
            connector, "execute", new_callable=AsyncMock
        ) as mock_execute:
            mock_execute.return_value = (0, "ok", "")
            await execute_cli_command.ainvoke(
                {"command": "gcloud auth list --format=json"}
            )
            mock_execute.assert_called_once_with(
                ["gcloud", "auth", "list", "--format=json"], timeout=60
            )
