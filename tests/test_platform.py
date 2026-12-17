"""Unit and API tests for the AI Content Research Platform."""

from __future__ import annotations

import asyncio
from unittest.mock import patch

import httpx
import pytest

from agents.research_agent import research_agent
from agents.strategist_agent import strategist_agent
from agents.writer_agent import writer_agent
from app import app
from config.settings import _normalize_model, validate_settings
from pipeline.content_pipeline import PipelineError, run_pipeline
from tasks.research_task import research_task
from tasks.strategy_task import strategy_task
from tasks.writing_task import writing_task
from tools.web_search_tool import web_search, web_search_tool


def test_normalize_model():
    assert _normalize_model(None) == "groq/openai/gpt-oss-20b"
    assert _normalize_model("llama-3.3-70b-versatile") == "groq/llama-3.3-70b-versatile"
    assert _normalize_model("MODEL=groq/openai/gpt-oss-20b") == "groq/openai/gpt-oss-20b"
    assert _normalize_model("groq/qwen/qwen3.8-27b") == "groq/qwen/qwen3.8-27b"


def test_task_factories_are_callable_and_wired():
    r_task = research_task(research_agent, "AI in Healthcare")
    s_task = strategy_task(strategist_agent, "AI in Healthcare", context=[r_task])
    w_task = writing_task(writer_agent, "AI in Healthcare", context=[r_task, s_task])

    assert r_task.agent == research_agent
    assert s_task.agent == strategist_agent
    assert w_task.agent == writer_agent
    assert s_task.context == [r_task]
    assert w_task.context == [r_task, s_task]


def test_web_search_handles_missing_api_key_gracefully(monkeypatch):
    monkeypatch.setenv("TAVILY_API_KEY", "")
    assert web_search("AI healthcare") == []
    output = web_search_tool.run("AI healthcare")
    assert "TAVILY_API_KEY is not set" in output


def test_web_search_handles_empty_query():
    assert web_search("   ") == []
    assert "empty query" in web_search_tool.run("   ").lower()


def test_validate_settings_raises_when_groq_missing(monkeypatch):
    monkeypatch.setattr("config.settings.GROQ_API_KEY", "")
    with pytest.raises(EnvironmentError, match="GROQ_API_KEY"):
        validate_settings()


def test_run_pipeline_rejects_empty_topic():
    with pytest.raises(ValueError, match="empty"):
        run_pipeline("   ")


async def _request(method: str, path: str, **kwargs):
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        return await client.request(method, path, **kwargs)


def test_fastapi_health_and_validation():
    resp = asyncio.run(_request("GET", "/health"))
    assert resp.status_code == 200
    body = resp.json()
    assert "status" in body
    assert "model" in body
    assert "groq_configured" in body

    bad_resp = asyncio.run(_request("POST", "/generate", json={"topic": ""}))
    assert bad_resp.status_code == 422


def test_fastapi_generate_with_mocked_pipeline():
    mock_result = {
        "topic": "Top AI Trends in Healthcare",
        "model": "groq/qwen/qwen3.8-27b",
        "research": "Research brief",
        "strategy": "Article strategy",
        "article": "# Top AI Trends in Healthcare\n\nArticle body.",
        "output_path": "outputs/top-ai-trends-in-healthcare.md",
    }

    with patch("app.run_pipeline", return_value=mock_result):
        resp = asyncio.run(_request("POST", "/generate", json={"topic": "Top AI Trends in Healthcare"}))

    assert resp.status_code == 200
    assert resp.json()["article"].startswith("# Top AI Trends in Healthcare")


def test_fastapi_generate_maps_pipeline_error():
    with patch("app.run_pipeline", side_effect=PipelineError("Groq API rate limit exceeded.")):
        resp = asyncio.run(_request("POST", "/generate", json={"topic": "AI Healthcare"}))
    assert resp.status_code == 429
