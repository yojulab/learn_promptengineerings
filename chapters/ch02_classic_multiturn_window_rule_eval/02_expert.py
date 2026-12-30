"""Expert demo: Multi-turn sliding window retention analyzer & weighted rule evaluator (disk data)."""

from __future__ import annotations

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


class RuleSpec(BaseModel):
    """Deterministic evaluation checklist specification."""

    required_keywords: list[str] = Field(default_factory=list)
    forbidden_terms: list[str] = Field(default_factory=list)
    min_chars: int = Field(default=10, ge=1)
    max_chars: int = Field(default=300, ge=10)
    must_end_with_period: bool = True


class RuleEvalResult(BaseModel):
    """Structured score output from deterministic rule evaluation."""

    total_score: float = Field(ge=0.0, le=1.0)
    passed: bool
    checks: dict[str, bool]
    notes: list[str] = Field(default_factory=list)


@dataclass
class ConversationBuffer:
    """Conversation buffer with pinned system prompt and fixed-turn windowing."""

    system_prompt: str
    messages: list[dict[str, str]]

    def __init__(self, system_prompt: str) -> None:
        self.system_prompt = system_prompt
        self.messages = []

    def add_turn(self, user: str, assistant: str) -> None:
        self.messages.append({"role": "user", "content": user})
        self.messages.append({"role": "assistant", "content": assistant})

    def get_window(self, max_turns: int) -> list[dict[str, str]]:
        keep = max(0, max_turns) * 2
        sliced = self.messages[-keep:] if keep > 0 else []
        return [{"role": "system", "content": self.system_prompt}, *sliced]

    def estimate_tokens(self, window: list[dict[str, str]]) -> int:
        chars = sum(len(m["content"]) for m in window)
        return max(1, int(round(chars / 2.5)))


def evaluate_response(response: str, rule: RuleSpec) -> RuleEvalResult:
    """Run weighted deterministic checklist evaluation."""
    text = response.strip()
    checks = {
        "required_keywords": all(kw in text for kw in rule.required_keywords),
        "no_forbidden_terms": all(bad not in text for bad in rule.forbidden_terms),
        "length_in_bounds": rule.min_chars <= len(text) <= rule.max_chars,
        "ends_with_period": (text.endswith(".") or text.endswith("다.")) if rule.must_end_with_period else True,
    }
    weights = {
        "required_keywords": 0.45,
        "no_forbidden_terms": 0.25,
        "length_in_bounds": 0.15,
        "ends_with_period": 0.15,
    }
    notes = [f"failed:{k}" for k, ok in checks.items() if not ok]
    total = sum(weights[k] for k, ok in checks.items() if ok)
    return RuleEvalResult(
        total_score=round(total, 4),
        passed=all(checks.values()),
        checks=checks,
        notes=notes,
    )


def _simulate_answer(window: list[dict[str, str]]) -> str:
    joined = " ".join(m["content"] for m in window)
    if "땅콩" in joined and "예산 2만원" in joined:
        return "땅콩을 제외하고 예산 2만원 이내의 과일 요거트 볼을 추천드립니다."
    if "땅콩" in joined:
        return "땅콩을 제외한 과일 요거트 볼을 추천드립니다."
    return "일반 견과류 크로와상을 추천드립니다."


def run_expert(save_output: bool = True) -> dict[str, Any]:
    """Compare retention and rule-eval scores across window sizes using disk session data."""
    seed_everything(42)
    bundle = load_multiturn_sessions()
    diet = bundle["diet_session"]
    buf = ConversationBuffer(system_prompt=bundle["system_prompt"])
    for turn in diet["turns"]:
        buf.add_turn(turn["user"], turn["assistant"])

    rule = RuleSpec(**diet["rule_spec"])

    with measure_latency("window_sweep") as timer:
        sweep: list[dict[str, Any]] = []
        for k in (1, 2, 3, 5):
            win = buf.get_window(max_turns=k)
            ans = _simulate_answer(win)
            res = evaluate_response(ans, rule)
            joined = " ".join(m["content"] for m in win)
            sweep.append(
                {
                    "max_turns": k,
                    "window_msgs": len(win),
                    "tokens_est": buf.estimate_tokens(win),
                    "early_allergy_retained": "땅콩" in joined,
                    "budget_retained": "예산 2만원" in joined,
                    "score": res.total_score,
                    "passed": res.passed,
                    "notes": res.notes,
                }
            )

    report = {
        "session_id": diet["session_id"],
        "total_turns": len(diet["turns"]),
        "sweep": sweep,
        "small_window_score": sweep[0]["score"],
        "full_window_score": sweep[-1]["score"],
        "small_window_passed": sweep[0]["passed"],
        "full_window_passed": sweep[-1]["passed"],
        "elapsed_ms": timer["elapsed_ms"],
    }
    if save_output:
        out_path = write_output_json("ch02_multiturn_eval.json", report)
        report["output_path"] = str(out_path)
    return report


if __name__ == "__main__":
    print_report("ch02_expert", run_expert())
