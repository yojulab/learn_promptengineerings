# `learn_promptengineerings` 실습 데이터 (`data/`)

100% 오프라인·결정론적(`seed=42`)으로 재현 가능한 프롬프트/컨텍스트 엔지니어링 실습 데이터셋입니다.

## 디렉터리 구성

| 경로 | 설명 | Git 추적 |
| :--- | :--- | :--- |
| `data/prompts/support_tickets_ko.jsonl` | 한국어 고객/장애 티켓 16건 (포맷 엣지케이스 포함) | 추적 (Tracked) |
| `data/prompts/multiturn_sessions.json` | 멀티턴 식단 상담 세션 & 컨텍스트 엔지니어링 청크 번들 | 추적 (Tracked) |
| `data/outputs/` | 챕터 실행 시 생성되는 JSON 리포트 (`ch01_regex_eval.json` ~ `ch04_prompt_cache.json`) | 무시 (`.gitignore`) |

## 재생성 명령

```bash
/tmp/lecture_venv/bin/python -m shared.lecture_data
```
