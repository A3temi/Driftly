"""Exponential backoff retry utility for Driftly."""

import asyncio
import functools
from typing import Any, Callable, TypeVar

from agent.shared.exceptions import LLMError

T = TypeVar("T")


async def retry_with_backoff(
    func: Callable[..., Any],
    *args: Any,
    max_retries: int = 3,
    base_delay: float = 1.0,
    **kwargs: Any,
) -> Any:
    """Retry an async function with exponential backoff.

    Delays: 1s, 2s, 4s (base_delay * 2^attempt).
    After max_retries failures, raises LLMError with retries_exhausted=True.

    Args:
        func: The async callable to retry.
        *args: Positional arguments passed to func.
        max_retries: Maximum number of retry attempts (default 3).
        base_delay: Initial delay in seconds (default 1.0).
        **kwargs: Keyword arguments passed to func.

    Returns:
        The return value of func on success.

    Raises:
        LLMError: When all retry attempts are exhausted.
    """
    last_error: Exception | None = None
    for attempt in range(max_retries + 1):
        try:
            return await func(*args, **kwargs)
        except Exception as e:
            last_error = e
            if attempt < max_retries:
                delay = base_delay * (2**attempt)
                await asyncio.sleep(delay)

    raise LLMError(
        f"Failed after {max_retries + 1} attempts: {last_error}",
        retries_exhausted=True,
    )


def with_retry(max_retries: int = 3, base_delay: float = 1.0) -> Callable:
    """Decorator for adding retry with exponential backoff to async functions.

    Args:
        max_retries: Maximum number of retry attempts (default 3).
        base_delay: Initial delay in seconds (default 1.0).

    Returns:
        Decorator that wraps an async function with retry logic.

    Example:
        @with_retry(max_retries=3, base_delay=1.0)
        async def call_llm(prompt: str) -> str:
            ...
    """

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            return await retry_with_backoff(
                func, *args, max_retries=max_retries, base_delay=base_delay, **kwargs
            )

        return wrapper

    return decorator
