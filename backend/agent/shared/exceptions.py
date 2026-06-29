"""Custom exception types for the Driftly agent."""


class DriftlyError(Exception):
    """Base exception for all Driftly errors."""

    pass


class LLMError(DriftlyError):
    """Error from LLM API calls (Qwen Cloud).

    Attributes:
        retries_exhausted: True if all retry attempts have been exhausted.
    """

    def __init__(self, message: str, retries_exhausted: bool = False) -> None:
        super().__init__(message)
        self.retries_exhausted = retries_exhausted


class Neo4jError(DriftlyError):
    """Error from Neo4j database operations."""

    pass


class CLIError(DriftlyError):
    """Error from CLI command execution."""

    def __init__(self, message: str, provider: str | None = None) -> None:
        super().__init__(message)
        self.provider = provider


class CheckpointError(DriftlyError):
    """Error related to checkpoint/state persistence."""

    pass


class MigrationError(DriftlyError):
    """Error during migration execution."""

    def __init__(self, message: str, step_id: str | None = None, rollback_available: bool = False) -> None:
        super().__init__(message)
        self.step_id = step_id
        self.rollback_available = rollback_available
