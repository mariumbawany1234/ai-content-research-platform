"""File persistence utilities for generated articles and run metadata."""

from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re


def get_output_dir() -> Path:
    """Return a writable output directory (falling back to /tmp in serverless environments)."""
    if os.getenv("VERCEL") or os.getenv("AWS_LAMBDA_FUNCTION_NAME"):
        base = Path("/tmp") / "outputs"
    else:
        base = Path("outputs")
        if base.is_file():
            base.unlink()

    base.mkdir(parents=True, exist_ok=True)
    return base


def slugify_topic(topic: str) -> str:
    """Convert a topic string into a filesystem-safe filename stem."""
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", topic.strip().lower()).strip("-")
    return slug[:60] or "article"


def save_markdown(filename: str, content: str) -> Path:
    """Save markdown content to the output directory and return its path."""
    output_dir = get_output_dir()
    path = output_dir / filename
    path.write_text(content, encoding="utf-8")
    return path


def save_metadata(topic: str, output_file: str | None = None, model: str | None = None) -> Path:
    """Save generation metadata JSON to the output directory."""
    output_dir = get_output_dir()
    metadata = {
        "topic": topic,
        "output_file": output_file,
        "model": model,
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }
    path = output_dir / "metadata.json"
    path.write_text(json.dumps(metadata, indent=4), encoding="utf-8")
    return path
