"""Expert demo: Persona prompt variants, strict vs fallback regex & edge-case failure analysis."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from pydantic import BaseModel, Field

from shared.env_config import measure_latency, print_report, seed_everything


class ExtractedOrder(BaseModel):
    """Validated order entity schema."""

    date: str | None = Field(default=None, description="ISO or normalized YYYY-MM-DD date")
    email: str | None = Field(default=None, description="Customer email address")
    amount_krw: int | None = Field(default=None, ge=0, description="Amount normalized to KRW integer")
    failure_reasons: list[str] = Field(default_factory=list)


@dataclass(frozen=True)
class TestCase:
    case_id: str
    text: str
    expect_date: bool = True
    expect_email: bool = True
    expect_amount: bool = True


DEFAULT_CASES: list[TestCase] = [
    TestCase("clean_iso", "2026-03-15 주문 kim@example.com 금액 45,000원"),
    TestCase("slash_date", "2026/03/16 문의 lee@corp.co.kr 결제 120000원"),
    TestCase("korean_amount", "2026.03.17 접수 park@shop.kr 3만원 결제 완료"),
    TestCase("broken_email", "2026-03-18 오류 choi[at]example.com 환불 15,500원"),
    TestCase("missing_currency", "26년 3월 19일 주문 jung@mail.com 총액 89,000 확인"),
    TestCase("full_noise", "내일 연락 부탁드립니다. 담당자 확인 중"),
]


class PromptTemplateBuilder:
    """Builds zero-shot / few-shot persona prompts with strict negative constraints."""

    def __init__(self, persona: str, constraints: list[str]) -> None:
        self.persona = persona
        self.constraints = constraints

    def render(self, query: str, examples: list[tuple[str, str]] | None = None) -> str:
        sections = [
            f"### ROLE\n{self.persona}",
            "### CONSTRAINTS\n" + "\n".join(f"- {c}" for c in self.constraints),
        ]
        if examples:
            ex_lines = [f"Input: {src}\nOutput: {dst}" for src, dst in examples]
            sections.append("### FEW-SHOT EXAMPLES\n" + "\n---\n".join(ex_lines))
        sections.append(f"### USER INPUT\n{query}")
        return "\n\n".join(sections)


def _extract_strict(text: str) -> ExtractedOrder:
    date_m = re.search(r"\b(\d{4}-\d{2}-\d{2})\b", text)
    email_m = re.search(r"\b([\w.+-]+@[\w-]+\.[\w.-]+)\b", text)
    amount_m = re.search(r"(\d{1,3}(?:,\d{3})+원)", text)
    reasons: list[str] = []
    if not date_m:
        reasons.append("date_format_mismatch")
    if not email_m:
        reasons.append("email_missing_or_obfuscated")
    if not amount_m:
        reasons.append("amount_missing_comma_or_unit")
    amount_val = int(amount_m.group(1).replace(",", "").replace("원", "")) if amount_m else None
    return ExtractedOrder(
        date=date_m.group(1) if date_m else None,
        email=email_m.group(1) if email_m else None,
        amount_krw=amount_val,
        failure_reasons=reasons,
    )


def _extract_resilient(text: str) -> ExtractedOrder:
    date_val: str | None = None
    reasons: list[str] = []
    if m := re.search(r"(\d{4})[-/.](\d{2})[-/.](\d{2})", text):
        date_val = f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    elif m := re.search(r"(\d{2})년\s*(\d{1,2})월\s*(\d{1,2})일", text):
        date_val = f"20{m.group(1)}-{int(m.group(2)):02d}-{int(m.group(3)):02d}"
    else:
        reasons.append("date_unparseable")

    normalized_email_text = text.replace("[at]", "@").replace("(at)", "@")
    email_m = re.search(r"([\w.+-]+@[\w-]+\.[\w.-]+)", normalized_email_text)
    email_val = email_m.group(1) if email_m else None
    if not email_val:
        reasons.append("email_unparseable")

    amount_val: int | None = None
    if m := re.search(r"(\d+(?:\.\d+)?)\s*만\s*원", text):
        amount_val = int(float(m.group(1)) * 10_000)
    elif m := re.search(r"(\d[\d,]*)\s*원", text):
        amount_val = int(m.group(1).replace(",", ""))
    elif m := re.search(r"(?:총액|금액)\s*(\d[\d,]*)", text):
        amount_val = int(m.group(1).replace(",", ""))
    else:
        reasons.append("amount_unparseable")

    return ExtractedOrder(
        date=date_val,
        email=email_val,
        amount_krw=amount_val,
        failure_reasons=reasons,
    )


def _score_extractor(cases: list[TestCase], fn: Any) -> dict[str, Any]:
    total_fields = 0
    matched_fields = 0
    failure_tags: dict[str, int] = {}
    details: list[dict[str, Any]] = []
    for tc in cases:
        res: ExtractedOrder = fn(tc.text)
        total_fields += 3
        matched_fields += int(res.date is not None) + int(res.email is not None) + int(res.amount_krw is not None)
        for tag in res.failure_reasons:
            failure_tags[tag] = failure_tags.get(tag, 0) + 1
        details.append({"case_id": tc.case_id, **res.model_dump()})
    return {
        "field_recall": round(matched_fields / max(total_fields, 1), 4),
        "failure_rate": round(1.0 - (matched_fields / max(total_fields, 1)), 4),
        "failure_tags": failure_tags,
        "details": details,
    }


def run_expert() -> dict[str, Any]:
    """Compare strict vs resilient regex extraction with persona prompt rendering."""
    seed_everything(42)
    builder = PromptTemplateBuilder(
        persona="전자상거래 주문 정산 분석기",
        constraints=[
            "추측하지 말고 텍스트에 없는 필드는 null로 반환",
            "금액은 KRW 정수로 정규화",
            "날짜는 YYYY-MM-DD 형식만 허용",
        ],
    )
    rendered_few_shot = builder.render(
        DEFAULT_CASES[0].text,
        examples=[
            ("2026-01-01 a@b.com 10,000원", '{"date":"2026-01-01","email":"a@b.com","amount_krw":10000}'),
            ("2026/02/03 c@d.kr 2만원", '{"date":"2026-02-03","email":"c@d.kr","amount_krw":20000}'),
        ],
    )
    with measure_latency("regex_eval") as timer:
        strict_stats = _score_extractor(DEFAULT_CASES, _extract_strict)
        resilient_stats = _score_extractor(DEFAULT_CASES, _extract_resilient)

    return {
        "prompt_chars": len(rendered_few_shot),
        "cases_count": len(DEFAULT_CASES),
        "strict_field_recall": strict_stats["field_recall"],
        "resilient_field_recall": resilient_stats["field_recall"],
        "recall_gain": round(resilient_stats["field_recall"] - strict_stats["field_recall"], 4),
        "strict_failure_tags": strict_stats["failure_tags"],
        "resilient_failure_tags": resilient_stats["failure_tags"],
        "elapsed_ms": timer["elapsed_ms"],
    }


if __name__ == "__main__":
    print_report("ch01_expert", run_expert())
