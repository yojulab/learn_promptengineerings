"""Expert demo: Prompt caching manager, importance-scored context budgeter & cost/TTFT calculator."""

from __future__ import annotations

import hashlib
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from pydantic import BaseModel, Field

from shared.env_config import measure_latency, print_report, seed_everything
from shared.lecture_data import load_multiturn_sessions, write_output_json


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


def run_expert(save_output: bool = True) -> dict[str, Any]:
    """Simulate a multi-request workload from committed multiturn_sessions.json."""
    seed_everything(42)
    ctx = load_multiturn_sessions()["context_engineering_bundle"]
    system = ctx["system_prefix"]
    tools = ctx["tools"]
    few_shot = ctx["few_shot"]
    prefix_tokens = ctx["prefix_tokens"]
    token_budget = ctx["token_budget"]
    chunks = [ContextChunk(**c) for c in ctx["chunks"]]
    queries = ctx["queries"]

    cache = PrefixCache()
    with measure_latency("context_caching") as timer:
        key = cache.build_key(system, tools, few_shot)
        kept, used_tokens, dropped = compress_context(chunks, token_budget=token_budget)

        hit_count = 0
        total_cost_cached = 0.0
        total_cost_uncached = 0.0
        ttft_miss = 0.0
        ttft_hit = 0.0
        for i, q in enumerate(queries):
            is_hit = cache.lookup_or_store(key, prefix_tokens)
            if is_hit:
                hit_count += 1
            q_tokens = max(1, (len(q) + 2) // 3)
            stats_cached = estimate_cost_and_ttft(prefix_tokens, used_tokens + q_tokens, cache_hit=is_hit)
            stats_uncached = estimate_cost_and_ttft(prefix_tokens, used_tokens + q_tokens, cache_hit=False)
            total_cost_cached += stats_cached["cost_usd"]
            total_cost_uncached += stats_uncached["cost_usd"]
            if i == 0:
                ttft_miss = stats_cached["ttft_ms"]
            else:
                ttft_hit = stats_cached["ttft_ms"]

    savings_pct = round((1.0 - total_cost_cached / total_cost_uncached) * 100.0, 2)
    ttft_reduction_pct = round((1.0 - ttft_hit / ttft_miss) * 100.0, 2)
    report = {
        "prefix_cache_key": key,
        "requests": len(queries),
        "cache_hits": hit_count,
        "hit_rate": round(hit_count / max(len(queries), 1), 2),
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
    if save_output:
        out_path = write_output_json("ch04_prompt_cache.json", report)
        report["output_path"] = str(out_path)
    return report


if __name__ == "__main__":
    print_report("ch04_expert", run_expert())
