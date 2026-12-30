"""Expert demo: Prompt caching manager, importance-scored context budgeter & cost/TTFT calculator."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel, Field

from shared.env_config import measure_latency, print_report, seed_everything


class ContextChunk(BaseModel):
    """Dynamic context item eligible for budget-aware selection."""

    chunk_id: str
    text: str
    relevance: float = Field(ge=0.0, le=1.0)
    recency: float = Field(ge=0.0, le=1.0)
    pinned: bool = False

    @property
    def token_est(self) -> int:
        return max(1, (len(self.text) + 2) // 3)

    @property
    def importance(self) -> float:
        base = 0.65 * self.relevance + 0.35 * self.recency
        return round(min(1.0, base + (0.5 if self.pinned else 0.0)), 4)


@dataclass
class PrefixCache:
    """In-memory prompt prefix KV-cache simulator."""

    store: dict[str, int]

    def __init__(self) -> None:
        self.store = {}

    @staticmethod
    def build_key(system: str, tools: list[dict[str, Any]], few_shot: list[str]) -> str:
        canonical = json.dumps(
            {"system": system, "tools": tools, "few_shot": few_shot},
            ensure_ascii=False,
            sort_keys=True,
        )
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:24]

    def lookup_or_store(self, key: str, prefix_tokens: int) -> bool:
        if key in self.store:
            return True
        self.store[key] = prefix_tokens
        return False


def compress_context(chunks: list[ContextChunk], token_budget: int) -> tuple[list[ContextChunk], int, int]:
    """Select highest-importance chunks within strict token budget (pinned first)."""
    ordered = sorted(chunks, key=lambda c: (c.pinned, c.importance), reverse=True)
    kept: list[ContextChunk] = []
    used = 0
    dropped = 0
    for chunk in ordered:
        if used + chunk.token_est <= token_budget:
            kept.append(chunk)
            used += chunk.token_est
        else:
            dropped += 1
    return kept, used, dropped


def estimate_cost_and_ttft(
    prefix_tokens: int,
    suffix_tokens: int,
    cache_hit: bool,
    price_per_1m_input: float = 3.0,
    cached_discount: float = 0.1,
) -> dict[str, float]:
    """Compute per-request input USD cost and simulated prefill TTFT (ms)."""
    if cache_hit:
        effective_cost_tokens = prefix_tokens * cached_discount + suffix_tokens
        ttft_ms = 25.0 + suffix_tokens * 0.18 + prefix_tokens * 0.01
    else:
        effective_cost_tokens = prefix_tokens + suffix_tokens
        ttft_ms = 25.0 + (prefix_tokens + suffix_tokens) * 0.18
    cost_usd = (effective_cost_tokens / 1_000_000.0) * price_per_1m_input
    return {"cost_usd": round(cost_usd, 6), "ttft_ms": round(ttft_ms, 2)}


def run_expert() -> dict[str, Any]:
    """Simulate a multi-request workload with prefix caching and context budgeting."""
    seed_everything(42)
    system = "당신은 기업 보안 및 배포 규정 준수 엔지니어링 어시스턴트입니다. " * 25
    tools = [
        {"name": "query_policy", "args": {"topic": "str"}},
        {"name": "check_deploy", "args": {"service": "str", "env": "str"}},
    ]
    few_shot = [
        "Q: prod 배포 승인 조건? A: 2인 리뷰 및 보안 스캔 통과",
        "Q: 키 회전 주기? A: 최소 90일",
    ]
    prefix_tokens = 2400

    chunks = [
        ContextChunk(chunk_id="pin_policy", text="핵심 규정: 운영 DB 직접 쓰기 금지 및 감사 로그 필수.", relevance=0.9, recency=0.8, pinned=True),
        ContextChunk(chunk_id="rel_high", text="배포 파이프라인 체크리스트: Canary 10% -> 에러율 0.5% 미만 확인 -> 전체 롤아웃." * 2, relevance=0.95, recency=0.7),
        ContextChunk(chunk_id="noise_old", text="지난 분기 사내 카페테리아 메뉴 개편 안내 및 설문 링크 안내." * 3, relevance=0.05, recency=0.1),
        ContextChunk(chunk_id="rel_mid", text="롤백 절차: 이전 이미지 태그로 즉시 복원하고 포스트모템 티켓 생성." * 2, relevance=0.75, recency=0.6),
    ]

    cache = PrefixCache()
    token_budget = 85
    with measure_latency("context_caching") as timer:
        key = cache.build_key(system, tools, few_shot)
        kept, used_tokens, dropped = compress_context(chunks, token_budget=token_budget)

        # Simulate 5 requests with identical immutable prefix and varying dynamic queries
        hit_count = 0
        total_cost_cached = 0.0
        total_cost_uncached = 0.0
        ttft_miss = 0.0
        ttft_hit = 0.0
        for i in range(5):
            is_hit = cache.lookup_or_store(key, prefix_tokens)
            if is_hit:
                hit_count += 1
            stats_cached = estimate_cost_and_ttft(prefix_tokens, used_tokens + 20, cache_hit=is_hit)
            stats_uncached = estimate_cost_and_ttft(prefix_tokens, used_tokens + 20, cache_hit=False)
            total_cost_cached += stats_cached["cost_usd"]
            total_cost_uncached += stats_uncached["cost_usd"]
            if i == 0:
                ttft_miss = stats_cached["ttft_ms"]
            else:
                ttft_hit = stats_cached["ttft_ms"]

    savings_pct = round((1.0 - total_cost_cached / total_cost_uncached) * 100.0, 2)
    ttft_reduction_pct = round((1.0 - ttft_hit / ttft_miss) * 100.0, 2)
    return {
        "prefix_cache_key": key,
        "requests": 5,
        "cache_hits": hit_count,
        "hit_rate": round(hit_count / 5.0, 2),
        "token_budget": token_budget,
        "used_tokens": used_tokens,
        "dropped_chunks": dropped,
        "kept_chunk_ids": [c.chunk_id for c in kept],
        "cost_savings_pct": savings_pct,
        "ttft_miss_ms": ttft_miss,
        "ttft_hit_ms": ttft_hit,
        "ttft_reduction_pct": ttft_reduction_pct,
        "elapsed_ms": timer["elapsed_ms"],
    }


if __name__ == "__main__":
    print_report("ch04_expert", run_expert())
