"""Research agent definition for gathering structured facts and trends."""

from crewai import Agent
from config.llm import get_llm
from config.settings import MODEL
from tools.web_search_tool import web_search_tool

research_agent = Agent(
    role="AI Research Specialist",
    goal=(
        "Research the given topic using reliable web sources and produce a "
        "concise, fact-checked research brief with key examples, statistics, and sources."
    ),
    backstory=(
        "You are an expert AI industry researcher who quickly locates credible "
        "information, distills key trends and real-world implementations, and "
        "prepares tight, structured research briefs without fluff."
    ),
    tools=[web_search_tool],
    llm=get_llm(model=MODEL, temperature=0.2, max_tokens=900),
    max_iter=3,
    allow_delegation=False,
    verbose=True,
)
