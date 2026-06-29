"""Unit tests for the Qwen Cloud LLM configuration."""

import os
from unittest.mock import patch

import pytest

from agent.llm import get_chat_llm, get_fast_llm, get_llm, get_reasoning_llm


@pytest.fixture(autouse=True)
def set_api_key(monkeypatch):
    """Ensure QWEN_API_KEY is set for all tests."""
    monkeypatch.setenv("QWEN_API_KEY", "test-key-123")


def test_get_llm_default_config():
    """Default LLM uses qwen-plus model with correct base URL."""
    llm = get_llm()

    assert llm.model_name == "qwen-plus"
    assert llm.openai_api_base == "https://dashscope-intl.aliyuncs.com/compatible-mode/v1"
    assert llm.max_retries == 3
    assert llm.request_timeout == 30
    assert llm.temperature == 0.1


def test_get_llm_custom_params():
    """LLM respects custom model and temperature parameters."""
    llm = get_llm(model="qwen-max", temperature=0.5)

    assert llm.model_name == "qwen-max"
    assert llm.temperature == 0.5


def test_get_llm_reads_api_key_from_env():
    """API key is read from QWEN_API_KEY environment variable."""
    llm = get_llm()

    assert llm.openai_api_key.get_secret_value() == "test-key-123"


def test_get_llm_placeholder_when_key_not_set(monkeypatch):
    """API key defaults to placeholder when env var is not set."""
    monkeypatch.delenv("QWEN_API_KEY", raising=False)

    llm = get_llm()

    assert llm.openai_api_key.get_secret_value() == "not-set"


def test_get_reasoning_llm():
    """Reasoning LLM uses qwen-max with temperature 0."""
    llm = get_reasoning_llm()

    assert llm.model_name == "qwen-max"
    assert llm.temperature == 0.0


def test_get_chat_llm():
    """Chat LLM uses qwen-plus with temperature 0.3."""
    llm = get_chat_llm()

    assert llm.model_name == "qwen-plus"
    assert llm.temperature == 0.3


def test_get_fast_llm():
    """Fast LLM uses qwen-turbo with temperature 0."""
    llm = get_fast_llm()

    assert llm.model_name == "qwen-turbo"
    assert llm.temperature == 0.0
