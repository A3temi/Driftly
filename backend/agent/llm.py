"""Qwen Cloud LLM configuration for Driftly."""

import os

from langchain_openai import ChatOpenAI


def get_llm(model: str = "qwen-plus", temperature: float = 0.1) -> ChatOpenAI:
    """Get a configured Qwen Cloud LLM instance.

    Uses the OpenAI-compatible endpoint at dashscope-intl.aliyuncs.com.
    Includes built-in retry with exponential backoff (1s, 2s, 4s).

    Args:
        model: Qwen model name (default "qwen-plus").
        temperature: Sampling temperature (default 0.1).

    Returns:
        Configured ChatOpenAI instance pointing to Qwen Cloud.
    """
    api_key = os.environ.get("QWEN_API_KEY", "")
    if not api_key:
        api_key = "not-set"  # Placeholder to allow instantiation; calls will fail at runtime

    base_url = os.environ.get(
        "QWEN_API_BASE",
        "https://dashscope-intl.aliyuncs.com/compatible-mode/v1",
    )

    return ChatOpenAI(
        model=model,
        base_url=base_url,
        api_key=api_key,
        max_retries=3,
        timeout=30,
        temperature=temperature,
    )


def get_reasoning_llm() -> ChatOpenAI:
    """LLM for complex reasoning tasks (migration planning, cost analysis)."""
    return get_llm(model="qwen-max", temperature=0.0)


def get_chat_llm() -> ChatOpenAI:
    """LLM for conversational responses (chat interface)."""
    return get_llm(model="qwen-plus", temperature=0.3)


def get_fast_llm() -> ChatOpenAI:
    """LLM for quick, low-latency tasks (classification, routing)."""
    return get_llm(model="qwen-turbo", temperature=0.0)
