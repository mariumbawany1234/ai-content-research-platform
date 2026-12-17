"""Application configuration and environment validation."""

import os
from dotenv import load_dotenv

load_dotenv()

# Prevent LiteLLM from blocking startup with remote pricing map fetches
os.environ.setdefault("LITELLM_LOCAL_MODEL_COST_MAP", "True")

DEFAULT_MODEL = "groq/openai/gpt-oss-20b"
DEFAULT_STRATEGIST_MODEL = "groq/qwen/qwen3.8-27b"
DEFAULT_WRITER_MODEL = "groq/openai/gpt-oss-20b"


def _normalize_model(raw_model: str | None, default: str = DEFAULT_MODEL) -> str:
    """Normalize the configured model name for CrewAI/LiteLLM Groq usage."""
    if not raw_model:
        return default
    cleaned = raw_model.strip()
    if cleaned.startswith("MODEL="):
        cleaned = cleaned.split("=", 1)[1].strip()
    if not cleaned:
        return default
    if "/" not in cleaned:
        return f"groq/{cleaned}"
    return cleaned


def _parse_float(env_name: str, default: float) -> float:
    raw = os.getenv(env_name)
    if raw is None or not raw.strip():
        return default
    try:
        return float(raw.strip())
    except ValueError:
        return default


def _parse_int(env_name: str, default: int) -> int:
    raw = os.getenv(env_name)
    if raw is None or not raw.strip():
        return default
    try:
        return int(raw.strip())
    except ValueError:
        return default


GROQ_API_KEY: str | None = os.getenv("GROQ_API_KEY")
TAVILY_API_KEY: str | None = os.getenv("TAVILY_API_KEY")

MODEL: str = _normalize_model(os.getenv("MODEL"), default=DEFAULT_MODEL)
_raw_strategist_model = os.getenv("STRATEGIST_MODEL")
STRATEGIST_MODEL: str = (
    _normalize_model(_raw_strategist_model, default=DEFAULT_STRATEGIST_MODEL)
    if (_raw_strategist_model and _raw_strategist_model.strip())
    else (DEFAULT_STRATEGIST_MODEL if MODEL == DEFAULT_MODEL else MODEL)
)
_raw_writer_model = os.getenv("WRITER_MODEL")
WRITER_MODEL: str = (
    _normalize_model(_raw_writer_model, default=DEFAULT_WRITER_MODEL)
    if (_raw_writer_model and _raw_writer_model.strip())
    else (DEFAULT_WRITER_MODEL if MODEL == DEFAULT_MODEL else MODEL)
)
LLM_TEMPERATURE: float = _parse_float("LLM_TEMPERATURE", 0.3)
LLM_MAX_TOKENS: int = _parse_int("LLM_MAX_TOKENS", 1500)
LLM_TIMEOUT: int = _parse_int("LLM_TIMEOUT", 60)


def validate_settings(require_tavily: bool = False) -> None:
    """Validate required environment variables before running the pipeline."""
    missing: list[str] = []
    if not GROQ_API_KEY or not GROQ_API_KEY.strip():
        missing.append("GROQ_API_KEY")
    if require_tavily and (not TAVILY_API_KEY or not TAVILY_API_KEY.strip()):
        missing.append("TAVILY_API_KEY")

    if missing:
        keys = ", ".join(missing)
        raise EnvironmentError(
            f"Missing required environment variable(s): {keys}. "
            "Set them in your .env file or deployment environment."
        )
