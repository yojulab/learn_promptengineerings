# Ch04. 컨텍스트 엔지니어링 & 프롬프트 캐싱

## 1. 학습 목표 & 데이터

- `data/prompts/multiturn_sessions.json` 번들로 불변 Prefix 해시 기반 Prompt Caching과 중요도 기반 토큰 예산 압축의 비용/TTFT 절감 효과를 측정합니다.
- 결과 리포트: `data/outputs/ch04_prompt_cache.json`

## 2. 4가지 실행 모드

```bash
# 1) 직접 실행 (PYTHONPATH 불필요)
env -u PYTHONPATH /tmp/lecture_venv/bin/python chapters/ch04_modern_context_engineering_caching/01_beginner.py
env -u PYTHONPATH /tmp/lecture_venv/bin/python chapters/ch04_modern_context_engineering_caching/02_expert.py

# 2) pytest
/tmp/lecture_venv/bin/pytest chapters/ch04_modern_context_engineering_caching -v

# 3) 노트북: lab_minimal.ipynb 실행 (cwd = ch04 폴더)
# 4) Docker: cd dockers && ./run.sh exec app pytest chapters/ch04_modern_context_engineering_caching -v
```
