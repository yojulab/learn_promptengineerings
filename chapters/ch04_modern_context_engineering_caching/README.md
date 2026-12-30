# ch04_modern_context_engineering_caching

## 1. 단원 학습 목표 & 아키텍처 위치

- 불변 프리픽스(`system` + `tools` + `few-shot`)와 동적 접미사(`user query` + `retrieved context`)를 분리해 **Prompt Caching 해시 적중률**을 극대화합니다.
- 중요도 점수(recency + relevance + pinned) 기반 **Context Budgeter / Compressor**를 구현해 토큰 한도를 엄격히 준수합니다.
- 캐시 적중 시 입력 토큰 비용과 **TTFT(Time-To-First-Token) 절감 효과**를 정량적으로 계산합니다.

## 2. 아키텍처 / 파이프라인 다이어그램 (Mermaid)

```mermaid
flowchart LR
    A["Immutable Prefix (System / Tools / Few-shot)"] --> B["SHA-256 Prefix Cache Key"]
    C["Dynamic Suffix (Context Chunks + Query)"] --> D["Importance-Scored Context Budgeter"]
    B --> E["Cache-Hit Simulator (Cost & TTFT)"]
    D --> E
    E --> F["최종 프롬프트 & 절감 리포트"]
```

## 3. 디렉터리 및 소스 파일 구조

| 파일 | 설명 |
| :--- | :--- |
| `01_beginner.py` | 불변 Prefix 해시 비교 및 단순 토큰 예산 절단 예제 |
| `02_expert.py` | Prefix 캐시 매니저, 중요도 기반 컨텍스트 압축기, 비용/TTFT 계산기 |
| `lab_minimal.ipynb` | Beginner vs Expert 비교 실행 노트북 |
| `test_ch04.py` | Prefix 캐시 적중, 토큰 예산 준수, 비용/TTFT 절감 불변식 테스트 |

## 4. 실습 방식 & 실행 명령어

### Docker 실행
```bash
cd dockers && ./run.sh exec app python chapters/ch04_modern_context_engineering_caching/01_beginner.py
cd dockers && ./run.sh exec app python chapters/ch04_modern_context_engineering_caching/02_expert.py
cd dockers && ./run.sh exec app pytest chapters/ch04_modern_context_engineering_caching -v
```

### 로컬 실행
```bash
PYTHONPATH=. /tmp/lecture_venv/bin/python chapters/ch04_modern_context_engineering_caching/01_beginner.py
PYTHONPATH=. /tmp/lecture_venv/bin/python chapters/ch04_modern_context_engineering_caching/02_expert.py
PYTHONPATH=. /tmp/lecture_venv/bin/pytest chapters/ch04_modern_context_engineering_caching -v
```

### AI CLI 실습 프롬프트 예시
1. `"ch04 02_expert.py에서 타임스탬프를 system prompt 앞부분에 넣으면 캐시 히트율이 어떻게 무너지는지 보여줘."`
2. `"token_budget을 180으로 줄였을 때 pinned 청크가 유지되고 저점수 청크가 먼저 탈락하는지 확인해줘."`
3. `"10,000건 요청 기준 캐시 미사용 대비 월간 입력 비용 절감액을 계산해줘."`

## 5. 핵심 체크리스트 & 실무 팁

- [ ] 현재 시각·요청 ID 같은 변동 값을 **불변 Prefix에 절대 섞지 않았는가?**
- [ ] 도구 정의(`tools`) JSON 키 순서를 정규화(`sort_keys=True`)해 직렬화 흔들림으로 인한 캐시 미스를 방지했는가?
- [ ] 컨텍스트 예산 초과 시 단순 앞/뒤 자르기 대신 **중요도 점수 + pinned 우선순위**로 압축하는가?
