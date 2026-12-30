"""Beginner demo: Immutable prefix hash for prompt caching & basic token budget."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.env_config import print_report, seed_everything
from shared.lecture_data import load_multiturn_sessions


def prefix_hash(system_prompt: str, tools_json: str, few_shot: str) -> str:
    """Compute stable SHA-256 hash for cacheable immutable prefix."""
    payload = f"{system_prompt}\n---\n{tools_json}\n---\n{few_shot}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def run_beginner() -> dict[str, Any]:
    """Compare cache key stability when dynamic user query changes."""
    seed_everything(42)
    ctx = load_multiturn_sessions()["context_engineering_bundle"]
    system = ctx["system_prefix"]
    tools = json.dumps(ctx["tools"], ensure_ascii=False, sort_keys=True)
    few_shot = "\n".join(ctx["few_shot"])

    key_req1 = prefix_hash(system, tools, few_shot)
    key_req2 = prefix_hash(system, tools, few_shot)
    key_broken = prefix_hash(f"[2026-03-15 10:00:01] {system}", tools, few_shot)

    return {
        "key_req1": key_req1,
        "key_req2": key_req2,
        "stable_cache_hit": key_req1 == key_req2,
        "broken_key_mismatch": key_req1 != key_broken,
    }


if __name__ == "__main__":
    print_report("ch04_beginner", run_beginner())
