"""Beginner demo: Fixed-turn sliding window buffer & rule checklist scorer."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.env_config import print_report, seed_everything
from shared.lecture_data import load_multiturn_sessions


def apply_sliding_window(messages: list[dict[str, str]], max_turns: int = 2) -> list[dict[str, str]]:
    """Keep system message pinned and retain only the last `max_turns` user/assistant pairs."""
    system_msgs = [m for m in messages if m["role"] == "system"]
    convo_msgs = [m for m in messages if m["role"] != "system"]
    keep_n = max_turns * 2
    return system_msgs + convo_msgs[-keep_n:]


def score_response(response: str, required_keywords: list[str], forbidden: list[str]) -> dict[str, Any]:
    """Deterministic keyword/forbidden checklist scorer."""
    matched = [kw for kw in required_keywords if kw in response]
    violations = [bad for bad in forbidden if bad in response]
    score = (len(matched) / max(len(required_keywords), 1)) - 0.5 * len(violations)
    return {
        "score": round(max(0.0, score), 3),
        "matched": matched,
        "violations": violations,
        "passed": len(matched) == len(required_keywords) and not violations,
    }


def run_beginner() -> dict[str, Any]:
    """Run minimal multi-turn window and rule scoring demo on disk session data."""
    seed_everything(42)
    bundle = load_multiturn_sessions()
    history: list[dict[str, str]] = [{"role": "system", "content": bundle["system_prompt"]}]
    for t in bundle["diet_session"]["turns"][:3]:
        history.append({"role": "user", "content": t["user"]})
        history.append({"role": "assistant", "content": t["assistant"]})

    windowed = apply_sliding_window(history, max_turns=2)
    all_text = " ".join(m["content"] for m in windowed)
    eval_res = score_response(
        "땅콩 없는 과일 샐러드를 추천드립니다.",
        required_keywords=["땅콩", "추천"],
        forbidden=["보장", "무조건"],
    )
    return {
        "original_messages": len(history),
        "windowed_messages": len(windowed),
        "system_preserved": windowed[0]["role"] == "system",
        "allergy_in_window": "땅콩" in all_text,
        "rule_eval": eval_res,
    }


if __name__ == "__main__":
    print_report("ch02_beginner", run_beginner())
