# Ch03. CoT · Self-Consistency · Pydantic v2 Structured Outputs

## 1. 학습 목표 & 데이터

- `data/prompts/support_tickets_ko.jsonl` 기반으로 다수결 CoT 추론 집계와 Pydantic v2 JSON 스키마 에러 피드백 자가 치유 루프를 검증합니다.
- 결과 리포트: `data/outputs/ch03_structured_outputs.json`

## 2. 4가지 실행 모드

```bash
# 1) 직접 실행 (PYTHONPATH 불필요)
env -u PYTHONPATH /tmp/lecture_venv/bin/python chapters/ch03_modern_cot_structured_outputs/01_beginner.py
env -u PYTHONPATH /tmp/lecture_venv/bin/python chapters/ch03_modern_cot_structured_outputs/02_expert.py

# 2) pytest
/tmp/lecture_venv/bin/pytest chapters/ch03_modern_cot_structured_outputs -v

# 3) 노트북: lab_minimal.ipynb 실행 (cwd = ch03 폴더)
# 4) Docker: cd dockers && ./run.sh exec app pytest chapters/ch03_modern_cot_structured_outputs -v
```
