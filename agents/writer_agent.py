"""AI content writer agent definition for final article generation."""

from crewai import Agent
from config.llm import get_llm
from config.settings import WRITER_MODEL

writer_agent = Agent(
    role="AI Content Writer",
    goal=(
        "Write a polished, publication-ready professional article grounded in the "
        "research brief and following the content strategy."
    ),
    backstory=(
        "You are an accomplished technology journalist and technical writer known for "
        "clear structure, concrete industry examples, accurate data, and authoritative prose."
    ),
    llm=get_llm(model=WRITER_MODEL, temperature=0.4, max_tokens=2200),
    max_iter=2,
    allow_delegation=False,
    verbose=True,
)
