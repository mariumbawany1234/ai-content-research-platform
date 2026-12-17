"""LLM factory and default Groq configuration for CrewAI agents."""

from typing import Any

from crewai import LLM
from config.settings import (
    LLM_MAX_TOKENS,
    LLM_TEMPERATURE,
    LLM_TIMEOUT,
    MODEL,
)


def get_llm(
    model: str | None = None,
    temperature: float | None = None,
    max_tokens: int | None = None,
    timeout: int | None = None,
) -> LLM:
    """Create a configured CrewAI LLM instance with safe token and rate-limit defaults."""
    resolved_model = model or MODEL
    kwargs: dict[str, Any] = {
        "model": resolved_model,
        "temperature": LLM_TEMPERATURE if temperature is None else temperature,
        "max_tokens": LLM_MAX_TOKENS if max_tokens is None else max_tokens,
        "timeout": LLM_TIMEOUT if timeout is None else timeout,
        "num_retries": 3,
    }
    if "gpt-oss" in resolved_model.lower():
        kwargs["reasoning_effort"] = "low"

    return LLM(**kwargs)


llm = get_llm()
