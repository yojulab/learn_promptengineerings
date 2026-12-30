"""Environment loading, deterministic seeding, timing, and offline-safe LLM helper."""

from __future__ import annotations

import json
import os
import random
import time
from contextlib import contextmanager
from typing import Any, Iterator

import httpx
import numpy as np
from dotenv import load_dotenv

load_dotenv(override=False)


def seed_everything(seed: int | None = None) -> int:
    """Seed Python stdlib and NumPy RNGs for reproducible offline experiments."""
    resolved = int(seed if seed is not None else os.getenv("RANDOM_SEED", "42"))
    random.seed(resolved)
    np.random.seed(resolved)
    return resolved


def is_offline_mode() -> bool:
    """Return True when offline deterministic fallback should be used."""
    flag = os.getenv("LECTURE_OFFLINE_FALLBACK", "true").strip().lower()
    if flag in {"1", "true", "yes", "on"}:
        return True
    return not bool(os.getenv("OPENAI_API_KEY", "").strip())


@contextmanager
def measure_latency(label: str = "task") -> Iterator[dict[str, float]]:
    """Measure elapsed wall-clock latency in milliseconds."""
    stats: dict[str, float] = {"elapsed_ms": 0.0}
    start = time.perf_counter()
    try:
        yield stats
    finally:
        stats["elapsed_ms"] = round((time.perf_counter() - start) * 1000.0, 3)


def print_report(title: str, data: dict[str, Any]) -> None:
    """Pretty-print a structured experiment report."""
    print(f"\n=== {title} ===")
    print(json.dumps(data, ensure_ascii=False, indent=2, default=str))


def call_openai_compatible(
    messages: list[dict[str, str]],
    model: str = "local-model",
    fallback_text: str = "[offline-fallback]",
    timeout: float = 5.0,
) -> dict[str, Any]:
    """Call an OpenAI-compatible chat endpoint with automatic offline fallback."""
    if is_offline_mode():
        return {"content": fallback_text, "source": "offline", "model": model}

    base_url = os.getenv("MODEL_API_URL", "http://ollama:11434/v1").rstrip("/")
    api_key = os.getenv("OPENAI_API_KEY", "EMPTY")
    try:
        with httpx.Client(timeout=timeout) as client:
            resp = client.post(
                f"{base_url}/chat/completions",
                headers={"Authorization": f"Bearer {api_key}"},
                json={"model": model, "messages": messages, "temperature": 0.0},
            )
            resp.raise_for_status()
            payload = resp.json()
            content = payload["choices"][0]["message"]["content"]
            return {"content": content, "source": "live", "model": model}
    except Exception as exc:  # pragma: no cover - network path
        return {
            "content": fallback_text,
            "source": "offline_fallback_on_error",
            "model": model,
            "error": str(exc),
        }
