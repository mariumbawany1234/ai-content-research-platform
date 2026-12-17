"""Production-ready CrewAI web search tool backed by Tavily."""

from __future__ import annotations

import logging
import os
from typing import Any

from crewai.tools import tool
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

MAX_RESULTS = 4
MAX_SNIPPET_CHARS = 320
MAX_OUTPUT_CHARS = 1800


def _truncate(text: str, limit: int) -> str:
    cleaned = " ".join(text.split())
    if len(cleaned) <= limit:
        return cleaned
    return cleaned[: limit - 3].rstrip() + "..."


def web_search(query: str, max_results: int = MAX_RESULTS) -> list[dict[str, str]]:
    """Search the web via Tavily and return normalized result dictionaries.

    Handles missing API keys, empty queries, and upstream API errors gracefully.
    """
    cleaned_query = (query or "").strip()
    if not cleaned_query:
        return []

    api_key = (os.getenv("TAVILY_API_KEY") or "").strip()
    if not api_key:
        logger.warning("TAVILY_API_KEY is not configured; skipping live web search.")
        return []

    try:
        from tavily import TavilyClient

        client = TavilyClient(api_key=api_key)
        response: dict[str, Any] = client.search(
            query=cleaned_query,
            search_depth="basic",
            max_results=max(1, min(max_results, 6)),
            include_answer=False,
            include_raw_content=False,
            timeout=20,
        )
    except Exception as exc:
        logger.warning("Tavily search error for query %r: %s", cleaned_query, exc)
        return []

    raw_results = response.get("results") or []
    normalized: list[dict[str, str]] = []
    for item in raw_results:
        if not isinstance(item, dict):
            continue
        title = str(item.get("title") or "Untitled Source").strip()
        url = str(item.get("url") or "").strip()
        content = _truncate(str(item.get("content") or ""), MAX_SNIPPET_CHARS)
        normalized.append(
            {
                "title": title,
                "url": url,
                "content": content,
            }
        )
    return normalized


def _format_results(query: str, results: list[dict[str, str]], has_key: bool) -> str:
    if not has_key:
        return (
            f"Live web search unavailable for '{query}' because TAVILY_API_KEY is not set. "
            "Synthesize accurate, established domain knowledge and clearly note that live web sources were unavailable."
        )
    if not results:
        return (
            f"No web search results were returned for '{query}'. "
            "Proceed carefully with established domain knowledge without fabricating URLs or statistics."
        )

    lines: list[str] = [f"Web search findings for '{query}':"]
    for idx, item in enumerate(results, start=1):
        lines.append(
            f"{idx}. {item['title']}\n"
            f"   URL: {item['url'] or 'N/A'}\n"
            f"   Summary: {item['content'] or 'No snippet available.'}"
        )

    formatted = "\n".join(lines)
    if len(formatted) > MAX_OUTPUT_CHARS:
        formatted = formatted[: MAX_OUTPUT_CHARS - 3].rstrip() + "..."
    return formatted


@tool("web_search_tool")
def web_search_tool(query: str) -> str:
    """Search the web for reliable, recent information on a topic.

    Args:
        query: Concise search query describing the topic or facts to look up.

    Returns:
        Formatted, concise search results with titles, URLs, and summaries.
    """
    cleaned_query = (query or "").strip()
    if not cleaned_query:
        return "Search skipped: empty query provided."

    has_key = bool((os.getenv("TAVILY_API_KEY") or "").strip())
    results = web_search(cleaned_query, max_results=MAX_RESULTS)
    return _format_results(cleaned_query, results, has_key=has_key)


# Backwards-compatible alias
search_tool = web_search_tool
