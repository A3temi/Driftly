"""State schema for the CLI authentication sub-graph.

Defines the CLIAgentState TypedDict that flows through the CLI agent's
LangGraph sub-graph for CLI installation and authentication verification.

Requirements: 1.1, 1.2, 1.3, 1.4
"""

from typing import Annotated, Optional

from langchain_core.messages import BaseMessage
from langgraph.graph import add_messages
from typing_extensions import TypedDict


class CLIAgentState(TypedDict):
    """State for the CLI authentication and connection sub-graph.

    Tracks installation and authentication status for both the source
    cloud provider (GCP or AWS) and the target provider (Alibaba Cloud).

    Attributes:
        messages: Conversation history with the user (uses add_messages reducer).
        provider: Source cloud provider identifier ('gcp' or 'aws').
        target_provider: Target cloud provider (always 'alibaba').
        source_cli_installed: Whether the source CLI binary was found in PATH.
        source_cli_authenticated: Whether source authentication verification succeeded.
        source_identity: The authenticated identity string for the source provider.
        target_cli_installed: Whether the target CLI binary was found in PATH.
        target_cli_authenticated: Whether target authentication verification succeeded.
        target_identity: The authenticated identity string for the target provider.
        error: Error message if any step failed.
    """

    messages: Annotated[list[BaseMessage], add_messages]
    provider: str  # "gcp" or "aws"
    target_provider: str  # always "alibaba"
    source_cli_installed: bool
    source_cli_authenticated: bool
    source_identity: str
    target_cli_installed: bool
    target_cli_authenticated: bool
    target_identity: str
    error: Optional[str]
