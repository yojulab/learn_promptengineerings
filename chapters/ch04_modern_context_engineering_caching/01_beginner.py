"""Beginner demo: Immutable prefix hash for prompt caching & basic token budget."""

from __future__ import annotations

import hashlib
from typing import Any

from shared.env_config import print_report, seed_everything


def prefix_hash(system_prompt: str, tools_json: str, few_shot: str) -> str:
    """Compute stable SHA-256 hash for cacheable immutable prefix."""
    payload = f"{system_prompt}\n---\n{tools_json}\n---\n{few_shot}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def run_beginner() -> dict[str, Any]:
    """Compare cache key stability when dynamic user query changes."""
    seed_everything(42)
    system = "당신은 사내 기술 문서 Q&A 어시스턴트입니다."
    tools = '{"search_docs":{"query":"string"}}'
    few_shot = "Q: 배포 방법? A: CI 파이프라인 실행"

    key_req1 = prefix_hash(system, tools, few_shot)
    key_req2 = prefix_hash(system, tools, few_shot)
    # Putting dynamic timestamp inside prefix breaks cache hit!
    key_broken = prefix_hash(f"[2026-03-15 10:00:01] {system}", tools, few_shot)

    return {
        "key_req1": key_req1,
        "key_req2": key_req2,
        "stable_cache_hit": key_req1 == key_req2,
        "broken_key_mismatch": key_req1 != key_broken,
    }


if __name__ == "__main__":
    print_report("ch04_beginner", run_beginner())
