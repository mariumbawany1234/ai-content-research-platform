"""FastAPI backend exposing the CrewAI Content Research Platform."""

from __future__ import annotations

import os

# Ensure CrewAI writes only to /tmp in read-only serverless runtimes (e.g. Vercel)
if os.getenv("VERCEL") or os.getenv("AWS_LAMBDA_FUNCTION_NAME"):
    os.environ["HOME"] = "/tmp"
    os.environ.setdefault("XDG_DATA_HOME", "/tmp")
    os.environ.setdefault("CREWAI_TRACING_ENABLED", "false")
    os.environ.setdefault("OTEL_SDK_DISABLED", "true")
    os.environ.setdefault("LITELLM_LOCAL_MODEL_COST_MAP", "True")

from fastapi import FastAPI, HTTPException
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from config.settings import GROQ_API_KEY, MODEL, TAVILY_API_KEY
from pipeline.content_pipeline import PipelineError, run_pipeline

app = FastAPI(
    title="AI Content Research Platform",
    description=(
        "Multi-agent CrewAI platform orchestrating Research, Content Strategy, "
        "and AI Content Writing powered by Groq and Tavily."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class GenerateRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=300, description="Topic to research and write about.")


class GenerateResponse(BaseModel):
    topic: str
    model: str
    research: str
    strategy: str
    article: str
    output_path: str | None = None


@app.get("/")
def root() -> dict:
    """Service overview and available endpoints."""
    return {
        "service": "AI Content Research Platform",
        "status": "running",
        "model": MODEL,
        "endpoints": {
            "health": "/health",
            "generate": "/generate",
            "docs": "/docs",
        },
    }


@app.get("/health")
def health() -> dict:
    """Health and environment readiness check (never exposes secret values)."""
    groq_ok = bool(GROQ_API_KEY and GROQ_API_KEY.strip())
    tavily_ok = bool(TAVILY_API_KEY and TAVILY_API_KEY.strip())
    return {
        "status": "healthy" if groq_ok else "degraded",
        "model": MODEL,
        "groq_configured": groq_ok,
        "tavily_configured": tavily_ok,
    }


@app.post("/generate", response_model=GenerateResponse)
@app.post("/api/generate", response_model=GenerateResponse, include_in_schema=False)
async def generate_article(payload: GenerateRequest) -> GenerateResponse:
    """Run the 3-agent CrewAI pipeline for the requested topic."""
    try:
        result = await run_in_threadpool(
            run_pipeline,
            topic=payload.topic,
            verbose=False,
            save_output=True,
        )
        return GenerateResponse(**result)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except EnvironmentError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except PipelineError as exc:
        detail = str(exc)
        status_code = 429 if "rate limit" in detail.lower() else 502
        raise HTTPException(status_code=status_code, detail=detail) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Unexpected server error: {exc}") from exc
