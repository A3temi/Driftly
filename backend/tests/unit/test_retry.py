"""Unit tests for the exponential backoff retry utility."""

import asyncio
from unittest.mock import AsyncMock, patch

import pytest

from agent.shared.exceptions import LLMError
from agent.shared.retry import retry_with_backoff, with_retry


@pytest.mark.asyncio
async def test_retry_succeeds_first_attempt():
    """Function succeeds on first call — no retries needed."""
    func = AsyncMock(return_value="ok")

    result = await retry_with_backoff(func, max_retries=3, base_delay=0.01)

    assert result == "ok"
    assert func.call_count == 1


@pytest.mark.asyncio
async def test_retry_succeeds_after_failures():
    """Function fails twice then succeeds on third attempt."""
    func = AsyncMock(side_effect=[RuntimeError("fail"), RuntimeError("fail"), "success"])

    result = await retry_with_backoff(func, max_retries=3, base_delay=0.01)

    assert result == "success"
    assert func.call_count == 3


@pytest.mark.asyncio
async def test_retry_exhausted_raises_llm_error():
    """All attempts fail — raises LLMError with retries_exhausted=True."""
    func = AsyncMock(side_effect=RuntimeError("always fails"))

    with pytest.raises(LLMError) as exc_info:
        await retry_with_backoff(func, max_retries=3, base_delay=0.01)

    assert exc_info.value.retries_exhausted is True
    assert "Failed after 4 attempts" in str(exc_info.value)
    # 1 initial + 3 retries = 4 total attempts
    assert func.call_count == 4


@pytest.mark.asyncio
async def test_retry_exponential_delays():
    """Verify exponential backoff delays: base_delay * 2^attempt."""
    func = AsyncMock(side_effect=[RuntimeError("fail")] * 3 + ["done"])
    delays_observed: list[float] = []

    original_sleep = asyncio.sleep

    async def mock_sleep(delay: float) -> None:
        delays_observed.append(delay)
        # Don't actually sleep in tests

    with patch("agent.shared.retry.asyncio.sleep", side_effect=mock_sleep):
        result = await retry_with_backoff(func, max_retries=3, base_delay=1.0)

    assert result == "done"
    assert delays_observed == [1.0, 2.0, 4.0]


@pytest.mark.asyncio
async def test_retry_with_args_and_kwargs():
    """Arguments and keyword arguments are forwarded to the function."""
    func = AsyncMock(return_value="result")

    result = await retry_with_backoff(func, "arg1", "arg2", max_retries=3, base_delay=0.01, key="val")

    func.assert_called_once_with("arg1", "arg2", key="val")
    assert result == "result"


@pytest.mark.asyncio
async def test_retry_preserves_original_error_message():
    """The LLMError message includes the original exception details."""
    func = AsyncMock(side_effect=ValueError("specific error message"))

    with pytest.raises(LLMError) as exc_info:
        await retry_with_backoff(func, max_retries=2, base_delay=0.01)

    assert "specific error message" in str(exc_info.value)


@pytest.mark.asyncio
async def test_with_retry_decorator():
    """The @with_retry decorator adds retry behavior to async functions."""
    call_count = 0

    @with_retry(max_retries=2, base_delay=0.01)
    async def flaky_function(x: int) -> int:
        nonlocal call_count
        call_count += 1
        if call_count < 3:
            raise RuntimeError("not yet")
        return x * 2

    result = await flaky_function(5)

    assert result == 10
    assert call_count == 3


@pytest.mark.asyncio
async def test_with_retry_decorator_exhausted():
    """The @with_retry decorator raises LLMError when retries exhausted."""

    @with_retry(max_retries=2, base_delay=0.01)
    async def always_fails() -> None:
        raise RuntimeError("nope")

    with pytest.raises(LLMError) as exc_info:
        await always_fails()

    assert exc_info.value.retries_exhausted is True


@pytest.mark.asyncio
async def test_retry_zero_retries():
    """With max_retries=0, function is called exactly once."""
    func = AsyncMock(side_effect=RuntimeError("fail"))

    with pytest.raises(LLMError):
        await retry_with_backoff(func, max_retries=0, base_delay=0.01)

    assert func.call_count == 1
