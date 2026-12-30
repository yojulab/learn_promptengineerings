"""Expert demo: Multi-path CoT Self-Consistency & Self-Healing Pydantic v2 on support tickets."""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Callable, Literal

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

import numpy as np
from pydantic import BaseModel, Field, ValidationError

from shared.env_config import measure_latency, print_report, seed_everything
from shared.lecture_data import load_support_tickets, write_output_json


class TicketDecision(BaseModel):
    """Strict Structured Output schema for customer support triage."""

    category: Literal["billing", "technical", "shipping"]
    priority: int = Field(ge=1, le=5)
    summary: str = Field(min_length=5, max_length=120)
    recommended_refund_krw: int = Field(ge=0, le=1_000_000)
    reasoning_steps: list[str] = Field(min_length=2)


def sample_cot_paths(
    base_order_krw: int,
    coupon_krw: int,
    n_paths: int = 5,
    noise_prob: float = 0.25,
) -> list[dict[str, Any]]:
    """Simulate N independent CoT reasoning paths (deterministic via numpy seed)."""
    true_amount = max(0, base_order_krw - coupon_krw)
    rng = np.random.default_rng(42)
    paths: list[dict[str, Any]] = []
    for i in range(n_paths):
        is_noisy = (i > 0) and (rng.random() < noise_prob)
        amount = true_amount + (5000 if is_noisy else 0)
        paths.append(
            {
                "path_id": i + 1,
                "steps": [
                    f"원 주문 금액 확인: {base_order_krw:,}원",
                    f"쿠폰 {coupon_krw:,}원 차감 계산 -> {amount:,}원",
                ],
                "answer": amount,
            }
        )
    return paths


def aggregate_self_consistency(paths: list[dict[str, Any]]) -> dict[str, Any]:
    """Majority-vote aggregation with consensus ratio and disagreement detection."""
    counter = Counter(p["answer"] for p in paths)
    best_answer, best_votes = counter.most_common(1)[0]
    ratio = best_votes / max(len(paths), 1)
    return {
        "best_answer": int(best_answer),
        "votes": int(best_votes),
        "total_paths": len(paths),
        "consensus_ratio": round(ratio, 4),
        "distribution": {str(k): int(v) for k, v in counter.items()},
        "needs_human_review": ratio < 0.6,
    }


def _compact_validation_error(exc: ValidationError) -> str:
    parts = []
    for err in exc.errors():
        loc = ".".join(str(x) for x in err["loc"])
        parts.append(f"{loc}: {err['msg']}")
    return "; ".join(parts)


def run_self_healing_structured_output(
    schema_cls: type[BaseModel],
    generator: Callable[[int, str | None], str],
    max_retries: int = 3,
) -> dict[str, Any]:
    """Validate LLM JSON against Pydantic v2 schema with error-feedback retry loop."""
    last_error: str | None = None
    attempts_log: list[dict[str, Any]] = []
    for attempt in range(1, max_retries + 1):
        raw = generator(attempt, last_error)
        try:
            payload = json.loads(raw)
            parsed = schema_cls.model_validate(payload)
            attempts_log.append({"attempt": attempt, "status": "ok"})
            return {
                "success": True,
                "attempts": attempt,
                "data": parsed.model_dump(),
                "attempts_log": attempts_log,
            }
        except json.JSONDecodeError as exc:
            last_error = f"JSON syntax error: {exc.msg}"
            attempts_log.append({"attempt": attempt, "status": "json_error", "error": last_error})
        except ValidationError as exc:
            last_error = _compact_validation_error(exc)
            attempts_log.append({"attempt": attempt, "status": "schema_error", "error": last_error})

    return {
        "success": False,
        "attempts": max_retries,
        "data": None,
        "last_error": last_error,
        "attempts_log": attempts_log,
    }


def run_expert(save_output: bool = True) -> dict[str, Any]:
    """Run CoT self-consistency + self-healing structured outputs on committed Korean tickets."""
    seed_everything(42)
    tickets = load_support_tickets()
    billing_ticket = tickets[0]

    with measure_latency("cot_structured") as timer:
        paths = sample_cot_paths(
            base_order_krw=billing_ticket["base_order_krw"],
            coupon_krw=billing_ticket["coupon_krw"],
            n_paths=5,
            noise_prob=0.35,
        )
        consensus = aggregate_self_consistency(paths)

        def simulated_llm(attempt: int, feedback: str | None) -> str:
            if attempt == 1:
                return '{"category": "billing", "priority": 9'
            if attempt == 2:
                return json.dumps(
                    {
                        "category": "billing",
                        "priority": 9,
                        "summary": "결제 금액 환불 요청",
                        "recommended_refund_krw": -500,
                        "reasoning_steps": ["확인"],
                    },
                    ensure_ascii=False,
                )
            assert feedback is not None and "priority" in feedback
            return json.dumps(
                {
                    "category": billing_ticket["category"],
                    "priority": billing_ticket["priority"],
                    "summary": f"{billing_ticket['ticket_id']} 쿠폰 차감 후 {consensus['best_answer']:,}원 환불 확정",
                    "recommended_refund_krw": consensus["best_answer"],
                    "reasoning_steps": [
                        f"원 주문 금액 {billing_ticket['base_order_krw']:,}원 검증",
                        f"Self-Consistency 합의 금액 {consensus['best_answer']:,}원 반영",
                    ],
                },
                ensure_ascii=False,
            )

        healing = run_self_healing_structured_output(TicketDecision, simulated_llm, max_retries=3)

        # Validate batch summaries across all 16 committed tickets
        valid_batch_count = 0
        for tk in tickets:
            expected_refund = max(0, tk["base_order_krw"] - tk["coupon_krw"])
            decision = TicketDecision(
                category=tk["category"],
                priority=tk["priority"],
                summary=f"{tk['ticket_id']} ({tk['edge_case']}) 분류 및 검토 완료",
                recommended_refund_krw=expected_refund,
                reasoning_steps=["티켓 본문 및 엣지케이스 점검", f"산출 금액 {expected_refund:,}원 검증"],
            )
            if decision.category == tk["category"]:
                valid_batch_count += 1

    report = {
        "tickets_validated": valid_batch_count,
        "consensus": consensus,
        "schema_title": TicketDecision.model_json_schema()["title"],
        "healing_success": healing["success"],
        "healing_attempts": healing["attempts"],
        "attempts_log": healing["attempts_log"],
        "validated_output": healing["data"],
        "elapsed_ms": timer["elapsed_ms"],
    }
    if save_output:
        out_path = write_output_json("ch03_structured_outputs.json", report)
        report["output_path"] = str(out_path)
    return report


if __name__ == "__main__":
    print_report("ch03_expert", run_expert())
