# Docker 실습 환경 가이드 (`learn_promptengineerings`)

## 1. 빠른 시작 (3단계)

```bash
cd dockers
chmod +x run.sh
./run.sh --profile app up -d --build
./run.sh exec app pytest -v
```

## 2. 데이터 준비 및 4가지 실행 모드

```bash
# 0) 결정론적 실습 데이터 재생성
./run.sh exec app python -m shared.lecture_data

# 1) 직접 스크립트 실행 (PYTHONPATH 불필요)
./run.sh exec app python chapters/ch01_classic_fewshot_persona_regex/01_beginner.py
./run.sh exec app python chapters/ch01_classic_fewshot_persona_regex/02_expert.py

# 2) pytest 전체 검증
./run.sh exec app pytest chapters -v

# 3) 노트북(lab_minimal.ipynb): 챕터 폴더 기준으로 코드 셀 실행
```

각 `02_expert.py` 리포트는 `data/outputs/` 아래 저장됩니다:
`ch01_regex_eval.json`, `ch02_multiturn_eval.json`, `ch03_structured_outputs.json`, `ch04_prompt_cache.json`.
