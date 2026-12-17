"""Strategy task factory for creating structured editorial blueprints."""

from crewai import Agent, Task


def strategy_task(
    agent: Agent,
    topic: str = "{topic}",
    context: list[Task] | None = None,
) -> Task:
    """Create the CrewAI content strategy task."""
    return Task(
        description=(
            f"Based on the research brief for '{topic}', design a clear, actionable "
            "article strategy (250-350 words max).\n\n"
            "Include these exact sections:\n"
            "1. Target Audience: Primary readers, expertise level, and reader goal.\n"
            "2. Article Title: Compelling, SEO-friendly, authoritative headline.\n"
            "3. Sections: Ordered H2/H3 outline (Introduction, 3-5 core body sections, Conclusion).\n"
            "4. Key Points: Bullet points mapping specific facts, examples, and stats from the research to each section.\n"
            "5. Writing Direction: Recommended tone, narrative angle, and closing takeaway.\n\n"
            "Stay concise so the writer receives clear, high-signal guidance."
        ),
        expected_output=(
            "A structured article strategy (under 350 words) containing Target Audience, "
            "Article Title, Sections outline, Key Points per section, and Writing Direction."
        ),
        agent=agent,
        context=context or [],
    )
