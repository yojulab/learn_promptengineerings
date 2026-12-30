# Ch02. 멀티턴 슬라이딩 윈도우 & 규칙 자동 평가

## 1. 학습 목표 & 데이터

- `data/prompts/multiturn_sessions.json`을 로드해 고정 턴 윈도우 크기별 제약 조건(알레르기·예산) 유지율과 체크리스트 점수를 평가합니다.
- 결과 리포트: `data/outputs/ch02_multiturn_eval.json`

## 2. 4가지 실행 모드

```bash
# 1) 직접 실행 (PYTHONPATH 불필요)
env -u PYTHONPATH /tmp/lecture_venv/bin/python chapters/ch02_classic_multiturn_window_rule_eval/01_beginner.py
env -u PYTHONPATH /tmp/lecture_venv/bin/python chapters/ch02_classic_multiturn_window_rule_eval/02_expert.py

# 2) pytest
/tmp/lecture_venv/bin/pytest chapters/ch02_classic_multiturn_window_rule_eval -v

# 3) 노트북: lab_minimal.ipynb 실행 (cwd = ch02 폴더)
# 4) Docker: cd dockers && ./run.sh exec app pytest chapters/ch02_classic_multiturn_window_rule_eval -v
```
