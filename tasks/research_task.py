"""Research task factory for collecting structured topic intelligence."""

from crewai import Agent, Task


def research_task(agent: Agent, topic: str = "{topic}") -> Task:
    """Create the CrewAI research task for a given agent and topic."""
    return Task(
        description=(
            f"Research the topic: {topic}\n\n"
            "Use web_search_tool (1 to 2 targeted queries maximum) to gather "
            "reliable, up-to-date information.\n\n"
            "Produce a concise, structured research brief (350-500 words max) covering:\n"
            "1. Background: What the topic is and why it matters now.\n"
            "2. Key Concepts: Core technologies, methods, or terminology.\n"
            "3. Industry Examples: Real companies, products, or deployments.\n"
            "4. Important Statistics: Verified numbers, adoption rates, or market data.\n"
            "5. Future Trends: Near-term outlook and emerging shifts.\n"
            "6. Sources: Titles and URLs returned by web_search_tool (do not invent URLs).\n\n"
            "Keep bullets crisp and avoid redundant prose."
        ),
        expected_output=(
            "A concise markdown research brief (under 500 words) with the 6 labeled "
            "sections: Background, Key Concepts, Industry Examples, Important Statistics, "
            "Future Trends, and Sources."
        ),
        agent=agent,
    )
