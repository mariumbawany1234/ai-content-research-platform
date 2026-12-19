# AI Content Research Platform

A production-ready multi-agent **AI Content Research Platform** built with **CrewAI**, **Groq**, **Tavily**, and **FastAPI**. Given any topic, three specialized AI agents collaborate sequentially to research live web sources, design an editorial strategy, and publish a structured, publication-ready Markdown article.

---

## Architecture

```text
User Input Topic (CLI or FastAPI)
        │
        ▼
┌────────────────────────────┐
│   AI Research Specialist   │ ──► Tavily Web Search Tool (web_search_tool)
│   (research_agent.py)      │     Gathers facts, examples, stats & URLs
└────────────────────────────┘
        │  Structured Research Brief
        ▼
┌────────────────────────────┐
│     Content Strategist     │
│   (strategist_agent.py)    │     Defines audience, title, outline & angle
└────────────────────────────┘
        │  Editorial Strategy + Research Context
        ▼
┌────────────────────────────┐
│      AI Content Writer     │
│     (writer_agent.py)      │     Writes polished Markdown article + sources
└────────────────────────────┘
        │
        ▼
Final Professional Article Output (Console / API JSON / outputs/*.md)
```

---

## Features

- **Multi-Agent CrewAI Orchestration**: Sequential collaboration across Research, Content Strategy, and Writing agents (`Process.sequential`).
- **Live Web Research**: Production-ready CrewAI `web_search_tool` powered by **Tavily**, with automatic snippet truncation and graceful fallback when `TAVILY_API_KEY` is missing or an API call fails.
- **Groq Rate-Limit & Token Optimization**: Configured for fast, reliable Groq inference (`groq/openai/gpt-oss-20b` with `reasoning_effort="low"` for Research & Writing, and `groq/qwen/qwen3.8-27b` for Strategy, configurable via `.env`) with explicit `max_tokens`, `temperature`, `max_rpm`, retry handling, and concise inter-agent context passing.
- **CLI & FastAPI Backend**: Run interactively via `python main.py`, pass a topic as an argument, or serve via FastAPI (`POST /generate`, `GET /health`).
- **Automatic Persistence**: Saves generated Markdown articles and `metadata.json` cleanly under `outputs/` (or `/tmp/outputs` in serverless/read-only environments).
- **Production Error Handling**: Validates required environment variables upfront and maps API authentication, rate-limit, context-size, and timeout errors to clear actionable messages.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Agent Framework | CrewAI (`crewai`) |
| LLM Inference | Groq via LiteLLM (`groq`, `groq/qwen/qwen3.8-27b`) |
| Web Search | Tavily (`tavily-python`) |
| Backend API | FastAPI & Uvicorn (`fastapi`, `uvicorn`) |
| Validation & Config | Pydantic, `python-dotenv` |
| Testing | Pytest (`pytest`) |
| Containerization | Docker (`Dockerfile`, `render.yaml`) |

---

## Project Structure

```text
ai-content-research-platform/
├── agents/
│   ├── __init__.py
│   ├── research_agent.py       # AI Research Specialist with web_search_tool
│   ├── strategist_agent.py     # Content Strategist agent
│   └── writer_agent.py         # AI Content Writer agent
├── config/
│   ├── __init__.py
│   ├── llm.py                  # CrewAI LLM factory with Groq settings
│   └── settings.py             # Environment loading & validation
├── pipeline/
│   └── content_pipeline.py     # Crew orchestration, context wiring, error handling
├── tasks/
│   ├── __init__.py
│   ├── research_task.py        # Research task factory
│   ├── strategy_task.py        # Strategy task factory
│   └── writing_task.py         # Writing task factory
├── tools/
│   ├── __init__.py
│   ├── web_search_tool.py      # Production Tavily CrewAI tool
│   └── search_tool.py          # Compatibility re-export
├── utils/
│   └── file_manager.py         # Markdown & metadata output utilities
├── tests/
│   └── test_platform.py        # Unit & FastAPI endpoint tests
├── app.py                      # FastAPI web service
├── main.py                     # CLI entrypoint
├── test_search.py              # Manual Tavily search verification script
├── Dockerfile                  # Production container image
├── render.yaml                 # Render Docker deployment blueprint
├── vercel.json                 # Vercel Python/FastAPI Large Functions config
├── .vercelignore               # Excludes local virtualenvs/tests from Vercel uploads
├── requirements.txt
├── .env.example
└── README.md
```

---

## Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/mariumbawany1234/ai-content-research-platform.git
   cd ai-content-research-platform
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv .venv
   # Windows (PowerShell)
   .\.venv\Scripts\Activate.ps1
   # macOS / Linux
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

---

## Environment Variables

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

| Variable | Required | Default | Description |
|---|---|---|---|
| `GROQ_API_KEY` | Yes | — | Groq API key from [console.groq.com](https://console.groq.com/) |
| `TAVILY_API_KEY` | Recommended | — | Tavily API key from [tavily.com](https://tavily.com/) for live web search |
| `MODEL` | No | `groq/openai/gpt-oss-20b` | Primary Groq model (`groq/openai/gpt-oss-20b`, `groq/qwen/qwen3.8-27b`, `groq/llama-3.3-70b-versatile`, `groq/llama-3.1-8b-instant`) |
| `STRATEGIST_MODEL` | No | `groq/qwen/qwen3.8-27b` | Dedicated Groq model for Content Strategist (distributes rate-limit budget) |
| `WRITER_MODEL` | No | `groq/openai/gpt-oss-20b` | Dedicated Groq model for AI Content Writer |
| `LLM_TEMPERATURE` | No | `0.3` | Sampling temperature |
| `LLM_MAX_TOKENS` | No | `1500` | Default max output tokens |
| `LLM_TIMEOUT` | No | `60` | Request timeout in seconds |

---

## Running Locally

### 1. CLI Workflow
Interactive prompt:
```bash
python main.py
```
Or pass the topic directly:
```bash
python main.py "Top AI Trends in Healthcare"
```

### 2. FastAPI Server
Start the API server:
```bash
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

Verify endpoints:
- `GET http://localhost:8000/health` — returns service health and configured provider readiness.
- `POST http://localhost:8000/generate` — runs the multi-agent pipeline:
  ```bash
  curl -X POST http://localhost:8000/generate \
    -H "Content-Type: application/json" \
    -d '{"topic": "Top AI Trends in Healthcare"}'
  ```
- Interactive Swagger docs: `http://localhost:8000/docs`

### 3. Run Tests
```bash
pytest -v
```

---

## Example Workflow

1. **Input**: `"Top AI Trends in Healthcare"`
2. **Research Agent** runs targeted Tavily queries via `web_search_tool` and outputs a concise 6-part research brief (Background, Key Concepts, Industry Examples, Important Statistics, Future Trends, Sources).
3. **Content Strategist** consumes the research brief and produces an editorial blueprint (Target Audience, SEO Title, H2/H3 Sections, Key Points, Writing Direction).
4. **AI Content Writer** combines the research brief and strategy blueprint into a complete ~800-word Markdown article with real-world examples, verified statistics, and cited URLs, saved under `outputs/`.

---

## Production Deployment

### Option 1: Vercel Deployment (Fluid Compute + Large Functions)
Live Deployment: `https://ai-content-research-platform-zeta.vercel.app`

Because `crewai` and its dependencies (`lancedb`, `pyarrow`, `litellm`, `numpy`) total ~729 MB uncompressed, they exceed Vercel's standard 500 MB Python bundle cap (`LAMBDA_SIZE_EXCEEDED`). To deploy CrewAI cleanly on Vercel without removing any agent or framework components:

1. **Enable Fluid Compute** on the Vercel project (configured in project settings / `vercel project update --fluid-compute`).
2. **Enable Large Functions (up to 5 GB)** by adding the environment variable:
   ```env
   VERCEL_SUPPORT_LARGE_FUNCTIONS=1
   ```
3. **Configure [vercel.json](vercel.json) and [.vercelignore](.vercelignore)** (`maxDuration: 300`, excluding `.venv/`, `tests/`, `outputs/`).
4. **Configure writable `/tmp` storage**: [app.py](app.py) redirects `HOME` and `XDG_DATA_HOME` to `/tmp` when `VERCEL` is set so CrewAI never writes to read-only directories.
5. **Set environment variables & deploy**:
   ```bash
   vercel env add VERCEL_SUPPORT_LARGE_FUNCTIONS production
   vercel env add GROQ_API_KEY production
   vercel env add TAVILY_API_KEY production
   vercel deploy --prod
   ```

### Option 2: Docker / Render / Railway / Cloud Run
This repository also includes a production `Dockerfile` and `render.yaml` for containerized PaaS hosting:

```bash
# Build and run locally with Docker
docker build -t ai-content-research-platform .
docker run -p 8000:8000 --env-file .env ai-content-research-platform
```

On **Render**:
1. Connect the GitHub repository (`render.yaml` is auto-detected).
2. Set `GROQ_API_KEY` and `TAVILY_API_KEY` in the Render dashboard environment variables.
3. Deploy and verify `GET /health` and `POST /generate`.
