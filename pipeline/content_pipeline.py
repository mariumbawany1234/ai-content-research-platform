"""Core CrewAI content research and article generation pipeline."""

from __future__ import annotations

from datetime import datetime, timezone
import logging
import time
from typing import Any

from crewai import Crew, Process

from agents.research_agent import research_agent
from agents.strategist_agent import strategist_agent
from agents.writer_agent import writer_agent
from config.settings import MODEL, WRITER_MODEL, validate_settings
from tasks.research_task import research_task
from tasks.strategy_task import strategy_task
from tasks.writing_task import writing_task
from utils.file_manager import save_markdown, save_metadata, slugify_topic

logger = logging.getLogger(__name__)


class PipelineError(RuntimeError):
    """Structured error raised when the content pipeline fails."""


def _classify_execution_error(exc: Exception) -> str:
    """Return a clear, user-friendly explanation for common LLM/API failures."""
    msg = str(exc)
    lower = msg.lower()

    if "rate_limit" in lower or "rate limit" in lower or "429" in lower:
        return (
            "Groq API rate limit exceeded. Wait briefly and retry, or configure "
            "WRITER_MODEL=groq/openai/gpt-oss-20b (or groq/llama-3.1-8b-instant) in .env."
        )
    if "authentication" in lower or "invalid api key" in lower or "401" in lower:
        return (
            "LLM authentication failed. Verify that GROQ_API_KEY in .env is valid and active."
        )
    if "context" in lower and ("length" in lower or "too large" in lower or "413" in lower):
        return (
            "Request exceeded model context or token limits. Reduce LLM_MAX_TOKENS "
            "or use a narrower topic."
        )
    if "timeout" in lower or "timed out" in lower or "connection" in lower:
        return f"Network or upstream API timeout while running CrewAI pipeline: {msg}"
    return f"Content pipeline execution failed: {msg}"


def _extract_task_raw(task: Any) -> str:
    output = getattr(task, "output", None)
    if output is None:
        return ""
    raw = getattr(output, "raw", None)
    return str(raw).strip() if raw else str(output).strip()


def run_pipeline(
    topic: str,
    verbose: bool = True,
    save_output: bool = True,
) -> dict[str, Any]:
    """Execute the Research -> Strategist -> Writer CrewAI workflow for a topic."""
    cleaned_topic = (topic or "").strip()
    if not cleaned_topic:
        raise ValueError("Topic cannot be empty. Please provide a valid topic string.")
    if len(cleaned_topic) > 300:
        raise ValueError("Topic is too long (maximum 300 characters).")

    validate_settings(require_tavily=False)

    research = research_task(research_agent, cleaned_topic)
    strategy = strategy_task(strategist_agent, cleaned_topic, context=[research])
    writing = writing_task(writer_agent, cleaned_topic, context=[research, strategy])

    crew = Crew(
        agents=[research_agent, strategist_agent, writer_agent],
        tasks=[research, strategy, writing],
        process=Process.sequential,
        max_rpm=8,
        verbose=verbose,
    )

    last_exc: Exception | None = None
    result = None
    for attempt in range(2):
        try:
            result = crew.kickoff(inputs={"topic": cleaned_topic})
            last_exc = None
            break
        except EnvironmentError:
            raise
        except Exception as exc:
            last_exc = exc
            lower = str(exc).lower()
            if attempt == 0 and ("rate_limit" in lower or "rate limit" in lower or "429" in lower):
                logger.warning("Groq rate limit hit; waiting 25s before retry.")
                time.sleep(25)
                continue
            break

    if last_exc is not None:
        friendly_message = _classify_execution_error(last_exc)
        logger.error("Pipeline error for topic %r: %s", cleaned_topic, last_exc)
        raise PipelineError(friendly_message) from last_exc

    article = (getattr(result, "raw", None) or str(result) or "").strip()
    if not article:
        raise PipelineError("CrewAI completed without generating article content.")

    output_path: str | None = None
    if save_output:
        try:
            timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
            filename = f"{slugify_topic(cleaned_topic)}_{timestamp}.md"
            saved_path = save_markdown(filename, article)
            save_metadata(cleaned_topic, output_file=str(saved_path), model=MODEL)
            output_path = str(saved_path)
        except Exception as exc:
            logger.warning("Failed to write output files: %s", exc)

    return {
        "topic": cleaned_topic,
        "model": f"{MODEL} (writer: {WRITER_MODEL})" if WRITER_MODEL != MODEL else MODEL,
        "research": _extract_task_raw(research),
        "strategy": _extract_task_raw(strategy),
        "article": article,
        "output_path": output_path,
    }
