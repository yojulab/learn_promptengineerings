# learn_promptengineerings

> **Part 3-1. LLM 4일차: 프롬프트 엔지니어링 → 컨텍스트 엔지니어링**

클래식 Zero/Few-shot·페르소나·정규식 파싱부터 멀티턴 슬라이딩 윈도우, Chain-of-Thought + Self-Consistency, Pydantic v2 Structured Outputs 자가 치유(Self-Healing) 루프, 그리고 Prompt Caching 기반 컨텍스트 예산 관리까지 오프라인 재현 가능한 실전 예제로 학습하는 저장소입니다.

## 아키텍처 개요

```mermaid
flowchart LR
    A["ch01: Few-shot / Persona (Regex 파싱)"] --> B["ch02: Multi-turn Window (규칙 자동 평가)"]
    B --> C["ch03: CoT + Self-Consistency (Structured Outputs)"]
    C --> D["ch04: Context Engineering (Prompt Caching)"]
```

## 실습 데이터 (`data/`)

- `data/prompts/support_tickets_ko.jsonl`: 한국어 고객/장애 티켓 16건 (포맷 엣지케이스 포함, tracked)
- `data/prompts/multiturn_sessions.json`: 멀티턴 식단 상담 세션 및 컨텍스트 청크 번들 (tracked)
- `data/outputs/`: 챕터 실행 리포트 JSON (`ch01_regex_eval.json` ~ `ch04_prompt_cache.json`, `.gitignore` 제외)

```bash
/tmp/lecture_venv/bin/python -m shared.lecture_data
```

## 4가지 실행 모드

1. **직접 실행 (`PYTHONPATH` 불필요)**
   ```bash
   env -u PYTHONPATH /tmp/lecture_venv/bin/python chapters/ch01_classic_fewshot_persona_regex/01_beginner.py
   env -u PYTHONPATH /tmp/lecture_venv/bin/python chapters/ch01_classic_fewshot_persona_regex/02_expert.py
   ```
2. **자동 검증 (`pytest`)**
   ```bash
   /tmp/lecture_venv/bin/pytest chapters -v
   ```
3. **경량 노트북 (`lab_minimal.ipynb`)**
   각 챕터 폴더 기준으로 코드 셀을 순서대로 실행합니다.
4. **Docker 실행**
   ```bash
   cd dockers
   chmod +x run.sh
   ./run.sh --profile app up -d --build
   ./run.sh exec app pytest -v
   ```

## 실습 파일 구성 가이드

| 파일 | 역할 | 권장 학습 방식 |
| :--- | :--- | :--- |
| `01_beginner.py` | 핵심 개념 최소 동작 코드 (40~70줄) | 원리 파악 및 입출력 구조 확인 |
| `02_expert.py` | Pydantic/dataclass 검증·정량 지표·예외 복구 코드 | 실무 패턴 및 성능 트레이드오프 분석 |
| `lab_minimal.ipynb` | Beginner vs Expert 비교 실행 노트북 | 단계별 출력 확인 및 파라미터 실험 |
| `test_chXX.py` | pytest 정량 불변식 자동 검증 | 회귀 테스트 및 과제 통과 확인 |

## 챕터 목록 (`chapters/`)

| 챕터 | 주제 | 핵심 기술 |
| :--- | :--- | :--- |
| `ch01_classic_fewshot_persona_regex` | Zero/Few-shot·페르소나·정규식 추출 | 템플릿 빌더, 정규식 엣지케이스 실패 분석 |
| `ch02_classic_multiturn_window_rule_eval` | 멀티턴 버퍼·슬라이딩 윈도우·규칙 평가 | 고정 턴 버퍼, 키워드/체크리스트 자동 채점 |
| `ch03_modern_cot_structured_outputs` | CoT·Self-Consistency·Structured Outputs | 다수결 집계, Pydantic v2 에러 피드백 재시도 |
| `ch04_modern_context_engineering_caching` | 컨텍스트 엔지니어링 & 프롬프트 캐싱 | Prefix 해시 분리, 중요도 기반 예산 압축, TTFT/비용 절감 |

---

## Legacy / Reference Archive

기존 저장소의 `codes/`, `docs/`, `dockers/Dockerfile`, `dockers/.env` 자료는 모두 보존되어 있으며 `dockers/docker-compose.yml`의 `legacy` 프로필로 기존 Docker 구성을 계속 사용할 수 있습니다.
