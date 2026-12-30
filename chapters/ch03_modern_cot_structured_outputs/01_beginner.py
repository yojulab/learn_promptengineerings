"""Beginner demo: CoT self-consistency majority voting & Pydantic JSON validation."""

from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from pydantic import BaseModel

from shared.env_config import print_report, seed_everything
from shared.lecture_data import load_support_tickets


class MathAnswer(BaseModel):
    reasoning: str
    final_answer: int


def self_consistency_vote(paths: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate multiple CoT reasoning paths by majority vote on final_answer."""
    counts = Counter(p["final_answer"] for p in paths)
    winner, votes = counts.most_common(1)[0]
    return {
        "winner": winner,
        "votes": votes,
        "total_paths": len(paths),
        "consensus_ratio": round(votes / len(paths), 3),
    }


def run_beginner() -> dict[str, Any]:
    """Run minimal CoT majority vote and schema validation on first ticket."""
    seed_everything(42)
    ticket = load_support_tickets()[0]
    expected = ticket["base_order_krw"] - ticket["coupon_krw"]
    paths = [
        {"reasoning": f"{ticket['base_order_krw']}-{ticket['coupon_krw']}={expected}", "final_answer": expected},
        {"reasoning": "계산 실수", "final_answer": expected - 5000},
        {"reasoning": "쿠폰 차감 확인", "final_answer": expected},
        {"reasoning": "검산 완료", "final_answer": expected},
        {"reasoning": "할인 누락", "final_answer": ticket["base_order_krw"]},
    ]
    vote = self_consistency_vote(paths)
    validated = MathAnswer(reasoning="다수결 합의 경로", final_answer=vote["winner"])
    return {
        "ticket_id": ticket["ticket_id"],
        "vote": vote,
        "validated": validated.model_dump(),
        "schema_fields": list(MathAnswer.model_json_schema()["properties"].keys()),
    }


if __name__ == "__main__":
    print_report("ch03_beginner", run_beginner())
