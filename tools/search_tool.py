"""Compatibility re-exports for the CrewAI web search tool."""

from tools.web_search_tool import search_tool, web_search, web_search_tool

__all__ = ["web_search", "web_search_tool", "search_tool"]
