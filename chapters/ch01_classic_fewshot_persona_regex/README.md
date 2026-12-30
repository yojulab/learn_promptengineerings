# Ch01. Zero/Few-shot · 페르소나 · 정규식 추출

## 1. 학습 목표 & 데이터

- `data/prompts/support_tickets_ko.jsonl`(16건 한국어 고객/장애 티켓)에서 엄격 정규식 vs 폴백 정규식의 필드 재현율과 실패 태그를 비교합니다.
- 결과 리포트: `data/outputs/ch01_regex_eval.json`

## 2. 4가지 실행 모드

```bash
# 1) 직접 실행 (PYTHONPATH 불필요)
env -u PYTHONPATH /tmp/lecture_venv/bin/python chapters/ch01_classic_fewshot_persona_regex/01_beginner.py
env -u PYTHONPATH /tmp/lecture_venv/bin/python chapters/ch01_classic_fewshot_persona_regex/02_expert.py

# 2) pytest
/tmp/lecture_venv/bin/pytest chapters/ch01_classic_fewshot_persona_regex -v

# 3) 노트북: lab_minimal.ipynb 실행 (cwd = ch01 폴더)
# 4) Docker: cd dockers && ./run.sh exec app pytest chapters/ch01_classic_fewshot_persona_regex -v
```
