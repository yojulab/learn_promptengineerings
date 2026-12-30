# Docker 실행 가이드 (`learn_promptengineerings`)

## 빠른 시작

```bash
cd dockers
chmod +x run.sh
./run.sh --profile app up -d --build
./run.sh exec app pytest -v
```

## 선택 프로필

- `app` (기본): 오프라인/CPU 실습 환경 (`Dockerfile.app`)
- `ollama`: 선택적 로컬 LLM 서버 (`ollama/ollama:latest`)
- `legacy`: 기존 `Dockerfile` / `.env` 기반 레거시 환경 보존용

## 문제 해결

- `.env.docker` 누락 오류: `dockers/.env.docker` 파일 존재 여부를 확인하세요.
- `PYTHONPATH` import 오류: 컨테이너 내부 기본 `PYTHONPATH=/apps/learn_promptengineerings`로 설정되어 있습니다.
