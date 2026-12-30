"""Beginner demo: CoT self-consistency majority voting & Pydantic JSON validation."""

from __future__ import annotations

from collections import Counter
from typing import Any

from pydantic import BaseModel

from shared.env_config import print_report, seed_everything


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
    """Run minimal CoT majority vote and schema validation."""
    seed_everything(42)
    paths = [
        {"reasoning": "12*3=36, 36+4=40", "final_answer": 40},
        {"reasoning": "12*3=36, 36-4=32", "final_answer": 32},
        {"reasoning": "36+4=40", "final_answer": 40},
        {"reasoning": "12*3+4=40", "final_answer": 40},
        {"reasoning": "12+3*4=24", "final_answer": 24},
    ]
    vote = self_consistency_vote(paths)
    validated = MathAnswer(reasoning="다수결 합의 경로", final_answer=vote["winner"])
    return {
        "vote": vote,
        "validated": validated.model_dump(),
        "schema_fields": list(MathAnswer.model_json_schema()["properties"].keys()),
    }


if __name__ == "__main__":
    print_report("ch03_beginner", run_beginner())
