"""Beginner demo: Zero-shot / Few-shot persona prompt builder & regex extractor (disk tickets)."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.env_config import print_report, seed_everything
from shared.lecture_data import load_support_tickets


def build_prompt(
    query: str,
    persona: str = "고객지원 분석가",
    examples: list[tuple[str, str]] | None = None,
) -> str:
    """Build a zero-shot or few-shot prompt with persona constraints."""
    lines = [
        f"[역할] 당신은 {persona}입니다.",
        "[규칙] 반드시 날짜, 이메일, 금액만 한 줄씩 추출하세요.",
    ]
    if examples:
        lines.append("[예시]")
        for src, dst in examples:
            lines.append(f"입력: {src}\n출력: {dst}")
    lines.append(f"[입력]\n{query}")
    return "\n\n".join(lines)


def extract_entities(text: str) -> dict[str, str | None]:
    """Extract date, email, and KRW amount with strict naive regexes."""
    date_m = re.search(r"\b(\d{4}-\d{2}-\d{2})\b", text)
    email_m = re.search(r"\b([\w.+-]+@[\w-]+\.[\w.-]+)\b", text)
    amount_m = re.search(r"(\d{1,3}(?:,\d{3})*원)", text)
    return {
        "date": date_m.group(1) if date_m else None,
        "email": email_m.group(1) if email_m else None,
        "amount": amount_m.group(1) if amount_m else None,
    }


def run_beginner() -> dict[str, Any]:
    """Run minimal zero-shot vs few-shot and regex extraction demo on committed ticket data."""
    seed_everything(42)
    sample = load_support_tickets()[0]["text"]
    few_shot_examples = [
        (
            "2026-01-10 주문 user@test.kr 12,000원",
            "date=2026-01-10, email=user@test.kr, amount=12,000원",
        )
    ]
    zero_prompt = build_prompt(sample)
    few_prompt = build_prompt(sample, examples=few_shot_examples)
    extracted = extract_entities(sample)
    return {
        "zero_shot_len": len(zero_prompt),
        "few_shot_len": len(few_prompt),
        "few_shot_has_examples": "[예시]" in few_prompt,
        "extracted": extracted,
        "extracted_count": sum(1 for v in extracted.values() if v is not None),
    }


if __name__ == "__main__":
    print_report("ch01_beginner", run_beginner())
