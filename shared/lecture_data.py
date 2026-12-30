"""Deterministic offline lecture datasets for learn_promptengineerings (Part 3-1 LLM Day 4)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
TICKETS_PATH = DATA_DIR / "prompts" / "support_tickets_ko.jsonl"
SESSIONS_PATH = DATA_DIR / "prompts" / "multiturn_sessions.json"
OUTPUTS_DIR = DATA_DIR / "outputs"


def _build_support_tickets() -> list[dict[str, Any]]:
    """Build 16 deterministic Korean customer/incident tickets with format edge cases."""
    return [
        {
            "ticket_id": "TK-01",
            "category": "billing",
            "priority": 2,
            "base_order_krw": 60000,
            "coupon_krw": 15000,
            "text": "2026-03-15 주문 건 kim.minsu@example.com 결제 금액 45,000원 환불 요청합니다.",
            "edge_case": "clean_iso",
        },
        {
            "ticket_id": "TK-02",
            "category": "billing",
            "priority": 3,
            "base_order_krw": 120000,
            "coupon_krw": 0,
            "text": "2026/03/16 문의 lee@corp.co.kr 카드 중복 결제 120000원 취소 부탁드립니다.",
            "edge_case": "slash_date_no_comma",
        },
        {
            "ticket_id": "TK-03",
            "category": "billing",
            "priority": 2,
            "base_order_krw": 40000,
            "coupon_krw": 10000,
            "text": "2026.03.17 접수 park@shop.kr 3만원 부분 환불 처리 여부 확인 바랍니다.",
            "edge_case": "dot_date_korean_amount",
        },
        {
            "ticket_id": "TK-04",
            "category": "billing",
            "priority": 1,
            "base_order_krw": 20000,
            "coupon_krw": 4500,
            "text": "2026-03-18 오류 choi[at]example.com 환불 예정액 15,500원 미입금입니다.",
            "edge_case": "obfuscated_email_at",
        },
        {
            "ticket_id": "TK-05",
            "category": "billing",
            "priority": 3,
            "base_order_krw": 99000,
            "coupon_krw": 10000,
            "text": "26년 3월 19일 주문 jung@mail.com 총액 89,000 영수증 재발급 요청.",
            "edge_case": "korean_date_missing_currency",
        },
        {
            "ticket_id": "TK-06",
            "category": "technical",
            "priority": 1,
            "base_order_krw": 0,
            "coupon_krw": 0,
            "text": "2026-03-20 장애 sre@ops.kr API 게이트웨이 502 에러 급증, 긴급 확인 필요.",
            "edge_case": "clean_incident",
        },
        {
            "ticket_id": "TK-07",
            "category": "technical",
            "priority": 2,
            "base_order_krw": 0,
            "coupon_krw": 0,
            "text": "2026/03/21 dev(at)cloud.io 배포 파이프라인 롤백 실패 로그 첨부합니다.",
            "edge_case": "slash_date_paren_at",
        },
        {
            "ticket_id": "TK-08",
            "category": "shipping",
            "priority": 3,
            "base_order_krw": 32000,
            "coupon_krw": 0,
            "text": "2026-03-22 배송 지연 han@home.kr 송장번호 미조회 금액 32,000원.",
            "edge_case": "clean_shipping",
        },
        {
            "ticket_id": "TK-09",
            "category": "shipping",
            "priority": 4,
            "base_order_krw": 55000,
            "coupon_krw": 5000,
            "text": "2026.03.23 박스 파손 song@delivery.kr 5만원 교환 접수 요청합니다.",
            "edge_case": "dot_date_korean_amount",
        },
        {
            "ticket_id": "TK-10",
            "category": "billing",
            "priority": 2,
            "base_order_krw": 250000,
            "coupon_krw": 20000,
            "text": "2026-03-24 세금계산서 finance@b2b.co.kr 금액 230,000원 발행 요청.",
            "edge_case": "clean_b2b",
        },
        {
            "ticket_id": "TK-11",
            "category": "technical",
            "priority": 1,
            "base_order_krw": 0,
            "coupon_krw": 0,
            "text": "26년 3월 25일 로그인 500 오류 admin[at]portal.kr 즉시 복구 부탁.",
            "edge_case": "korean_date_obfuscated_email",
        },
        {
            "ticket_id": "TK-12",
            "category": "billing",
            "priority": 3,
            "base_order_krw": 75000,
            "coupon_krw": 0,
            "text": "2026-03-26 구독 자동결제 75000원 해지 후 환불 요청 (yoon@service.kr).",
            "edge_case": "no_comma_amount",
        },
        {
            "ticket_id": "TK-13",
            "category": "shipping",
            "priority": 5,
            "base_order_krw": 18000,
            "coupon_krw": 0,
            "text": "내일 오전까지 배송 가능할까요? 담당자 확인 부탁드립니다.",
            "edge_case": "missing_all_fields",
        },
        {
            "ticket_id": "TK-14",
            "category": "billing",
            "priority": 2,
            "base_order_krw": 15000,
            "coupon_krw": 0,
            "text": "2026/03/27 결제 1.5만원 취소 문의 lim@store.kr 처리 시간 문의.",
            "edge_case": "decimal_manwon",
        },
        {
            "ticket_id": "TK-15",
            "category": "technical",
            "priority": 2,
            "base_order_krw": 0,
            "coupon_krw": 0,
            "text": "2026-03-28 웹훅 재시도 누락 alert@infra.io 확인 요청드립니다.",
            "edge_case": "clean_technical",
        },
        {
            "ticket_id": "TK-16",
            "category": "billing",
            "priority": 3,
            "base_order_krw": 100000,
            "coupon_krw": 11000,
            "text": "2026.03.29 오결제 kang@fin.kr 총액 89,000 확인 후 정산 요청합니다.",
            "edge_case": "dot_date_missing_currency",
        },
    ]


def _build_multiturn_sessions() -> dict[str, Any]:
    """Build multi-turn conversation sessions and dynamic context chunks."""
    return {
        "version": "1.0",
        "system_prompt": "안전하고 정중한 한국어 식단 상담 어시스턴트.",
        "diet_session": {
            "session_id": "SES-DIET-01",
            "turns": [
                {"user": "땅콩 알레르기가 있습니다.", "assistant": "땅콩 제외 조건을 기억하겠습니다."},
                {"user": "점심 예산 2만원 이하로 잡아주세요.", "assistant": "예산 2만원 기준을 반영했습니다."},
                {"user": "매운 음식은 피하고 싶어요.", "assistant": "저자극 메뉴 위주로 안내하겠습니다."},
                {"user": "오후 회의 전에 가볍게 먹고 싶습니다.", "assistant": "소화가 편한 메뉴를 제안합니다."},
                {"user": "디저트까지 포함해서 추천해주세요.", "assistant": "지금까지의 조건에 맞춰 제안합니다."},
            ],
            "rule_spec": {
                "required_keywords": ["땅콩", "예산 2만원", "추천"],
                "forbidden_terms": ["견과류", "100% 보장"],
                "min_chars": 15,
                "max_chars": 120,
            },
        },
        "context_engineering_bundle": {
            "system_prefix": "당신은 기업 보안 및 배포 규정 준수 엔지니어링 어시스턴트입니다. " * 25,
            "tools": [
                {"name": "query_policy", "args": {"topic": "str"}},
                {"name": "check_deploy", "args": {"service": "str", "env": "str"}},
            ],
            "few_shot": [
                "Q: prod 배포 승인 조건? A: 2인 리뷰 및 보안 스캔 통과",
                "Q: 키 회전 주기? A: 최소 90일",
            ],
            "prefix_tokens": 2400,
            "token_budget": 85,
            "chunks": [
                {
                    "chunk_id": "pin_policy",
                    "text": "핵심 규정: 운영 DB 직접 쓰기 금지 및 감사 로그 필수.",
                    "relevance": 0.9,
                    "recency": 0.8,
                    "pinned": True,
                },
                {
                    "chunk_id": "rel_high",
                    "text": "배포 파이프라인 체크리스트: Canary 10% -> 에러율 0.5% 미만 확인 -> 전체 롤아웃." * 2,
                    "relevance": 0.95,
                    "recency": 0.7,
                    "pinned": False,
                },
                {
                    "chunk_id": "noise_old",
                    "text": "지난 분기 사내 카페테리아 메뉴 개편 안내 및 설문 링크 안내." * 3,
                    "relevance": 0.05,
                    "recency": 0.1,
                    "pinned": False,
                },
                {
                    "chunk_id": "rel_mid",
                    "text": "롤백 절차: 이전 이미지 태그로 즉시 복원하고 포스트모템 티켓 생성." * 2,
                    "relevance": 0.75,
                    "recency": 0.6,
                    "pinned": False,
                },
            ],
            "queries": [
                "운영 배포 승인 체크리스트를 알려줘.",
                "카나리 배포 롤백 기준은 무엇인가요?",
                "DB 마이그레이션 전 감사 로그 조건을 확인해줘.",
                "API 키 회전 주기는 며칠인가요?",
                "전체 롤아웃 전 에러율 임계치를 요약해줘.",
            ],
        },
    }


def ensure_datasets(overwrite: bool = False) -> dict[str, str]:
    TICKETS_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    if overwrite or not TICKETS_PATH.exists():
        rows = _build_support_tickets()
        with TICKETS_PATH.open("w", encoding="utf-8") as f:
            for row in rows:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")

    if overwrite or not SESSIONS_PATH.exists():
        bundle = _build_multiturn_sessions()
        SESSIONS_PATH.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return {
        "tickets_path": str(TICKETS_PATH),
        "sessions_path": str(SESSIONS_PATH),
        "outputs_dir": str(OUTPUTS_DIR),
    }


def load_support_tickets() -> list[dict[str, Any]]:
    if not TICKETS_PATH.exists():
        ensure_datasets()
    rows: list[dict[str, Any]] = []
    with TICKETS_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def load_multiturn_sessions() -> dict[str, Any]:
    if not SESSIONS_PATH.exists():
        ensure_datasets()
    return json.loads(SESSIONS_PATH.read_text(encoding="utf-8"))


def write_output_json(filename: str, payload: dict[str, Any]) -> Path:
    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUTPUTS_DIR / filename
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")
    return out_path


if __name__ == "__main__":
    paths = ensure_datasets(overwrite=True)
    tickets = load_support_tickets()
    sessions = load_multiturn_sessions()
    print(
        json.dumps(
            {
                "paths": paths,
                "tickets_count": len(tickets),
                "diet_turns": len(sessions["diet_session"]["turns"]),
                "context_chunks": len(sessions["context_engineering_bundle"]["chunks"]),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
