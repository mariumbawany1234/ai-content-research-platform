"""Writing task factory for generating the final publication-ready article."""

from crewai import Agent, Task


def writing_task(
    agent: Agent,
    topic: str = "{topic}",
    context: list[Task] | None = None,
) -> Task:
    """Create the CrewAI article writing task."""
    return Task(
        description=(
            f"Write a complete, publication-ready professional article on '{topic}' "
            "using the provided research brief and content strategy.\n\n"
            "Requirements:\n"
            "- Follow the strategy's Article Title (as H1) and section outline.\n"
            "- Open with a strong hook and clear framing in the Introduction.\n"
            "- Use clean Markdown headings (H1, H2, H3) and readable paragraphs or bullets.\n"
            "- Incorporate concrete industry examples and verified statistics from the research brief without fabricating numbers or URLs.\n"
            "- End with an insightful Conclusion summarizing key takeaways.\n"
            "- Include a brief 'Sources' section listing any verified URLs from the research brief.\n"
            "- Target 750-1000 words in a polished, authoritative tone."
        ),
        expected_output=(
            "A complete, well-formatted Markdown article (750-1000 words) with an H1 title, "
            "introduction, structured H2/H3 sections, real-world examples, conclusion, and sources."
        ),
        agent=agent,
        context=context or [],
    )
