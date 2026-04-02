"""OpenRouter LLM client — single-provider implementation.

Uses langchain_openai.ChatOpenAI pointed at the OpenRouter API.
OpenRouter supports 200+ models from OpenAI, Anthropic, Google, Meta, etc.
Supports reasoning mode via extra_body for models that support it.
"""

import os
from typing import Any, Optional

from langchain_openai import ChatOpenAI


OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"


def _normalize_content(response):
    """Normalize LLM response.content from list-of-blocks to plain string.

    Handles provider response formats where .content is a list:
    - [{'type': 'reasoning', ...}, {'type': 'text', 'text': '...'}]
    - [{'type': 'thinking', ...}, {'type': 'text', 'text': '...'}]

    Extracts only 'text' blocks, discarding reasoning/thinking metadata.
    """
    content = response.content

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        text_parts = []
        for block in content:
            if isinstance(block, dict):
                if block.get("type") == "text":
                    text_parts.append(block.get("text", ""))
                elif "text" in block and block.get("type") not in ("reasoning", "thinking"):
                    text_parts.append(block.get("text", ""))
            elif isinstance(block, str):
                text_parts.append(block)
        return "\n".join(text_parts) if text_parts else str(content)

    return str(content)


class NormalizedChatOpenAI(ChatOpenAI):
    """ChatOpenAI with automatic content normalization."""

    def invoke(self, *args, **kwargs):
        response = super().invoke(*args, **kwargs)
        response.content = _normalize_content(response)
        return response


def create_llm_client(
    model: str,
    reasoning: bool = False,
    base_url: Optional[str] = None,
    api_key: Optional[str] = None,
    callbacks: Optional[list] = None,
    **kwargs,
) -> Any:
    """Create an LLM instance via OpenRouter.

    Args:
        model: OpenRouter model name (e.g., 'nvidia/nemotron-3-super-120b-a12b:free').
        reasoning: Enable reasoning/chain-of-thought mode for the model.
                   Use True for complex decision-making agents (managers, judges).
                   Use False for tool-calling agents and simple tasks (analysts, debaters).
        base_url: Override the OpenRouter base URL (optional).
        api_key: API key override. Defaults to OPENROUTER_API_KEY env var.
        callbacks: LangChain callback handlers.
        **kwargs: Extra kwargs passed to ChatOpenAI (timeout, max_retries, etc.).

    Returns:
        Configured NormalizedChatOpenAI instance.
    """
    resolved_key = api_key or os.getenv("OPENROUTER_API_KEY", "")

    llm_kwargs = {
        "model": model,
        "api_key": resolved_key,
        "base_url": base_url or OPENROUTER_BASE_URL,
    }

    # Enable reasoning mode via OpenRouter extra_body
    if reasoning:
        llm_kwargs["extra_body"] = {
            "extra_body": {"reasoning": {"enabled": True}}
        }

    if callbacks:
        llm_kwargs["callbacks"] = callbacks

    # Pass through supported kwargs
    for key in ("timeout", "max_retries", "http_client", "http_async_client", "streaming"):
        if key in kwargs:
            llm_kwargs[key] = kwargs[key]

    return NormalizedChatOpenAI(**llm_kwargs)
