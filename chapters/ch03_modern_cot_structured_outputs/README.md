# ch03_modern_cot_structured_outputs

## 1. 단원 학습 목표 & 아키텍처 위치

- Chain-of-Thought(CoT) 추론 경로를 다수 샘플링하고 **Self-Consistency 다수결 집계**로 단일 경로 오류를 보정합니다.
- Pydantic v2 `model_json_schema()` 기반 Structured Outputs 검증기를 구현합니다.
- 파싱/스키마 검증 실패 시 에러 메시지를 프롬프트에 피드백하여 복구하는 **Self-Healing Retry Loop**를 완성합니다.

## 2. 아키텍처 / 파이프라인 다이어그램 (Mermaid)

```mermaid
flowchart LR
    A["질의 입력"] --> B["Multi-Path CoT Sampler (N=5)"]
    B --> C["Self-Consistency Majority Vote"]
    C --> D["Pydantic v2 Schema Validator"]
    D -->|실패| E["Error-Feedback Self-Healing Retry"]
    E --> D
    D -->|성공| F["Validated Structured JSON"]
```

## 3. 디렉터리 및 소스 파일 구조

| 파일 | 설명 |
| :--- | :--- |
| `01_beginner.py` | CoT 다중 경로 다수결 집계 및 기본 JSON 검증 최소 예제 |
| `02_expert.py` | Self-Consistency 합의도 측정 + Pydantic v2 자가 치유 재시도 루프 |
| `lab_minimal.ipynb` | Beginner vs Expert 비교 실행 노트북 |
| `test_ch03.py` | 다수결 정답률, 자가 치유 복구 성공, 최대 재시도 제한 테스트 |

## 4. 실습 방식 & 실행 명령어

### Docker 실행
```bash
cd dockers && ./run.sh exec app python chapters/ch03_modern_cot_structured_outputs/01_beginner.py
cd dockers && ./run.sh exec app python chapters/ch03_modern_cot_structured_outputs/02_expert.py
cd dockers && ./run.sh exec app pytest chapters/ch03_modern_cot_structured_outputs -v
```

### 로컬 실행
```bash
PYTHONPATH=. /tmp/lecture_venv/bin/python chapters/ch03_modern_cot_structured_outputs/01_beginner.py
PYTHONPATH=. /tmp/lecture_venv/bin/python chapters/ch03_modern_cot_structured_outputs/02_expert.py
PYTHONPATH=. /tmp/lecture_venv/bin/pytest chapters/ch03_modern_cot_structured_outputs -v
```

### AI CLI 실습 프롬프트 예시
1. `"ch03 02_expert.py의 Self-Consistency 경로 수를 7개로 늘리고 합의도(consensus_ratio) 변화를 확인해줘."`
2. `"StructuredOutputSchema에 refund_reason enum 필드를 추가하고 Self-Healing 재시도가 복구하는지 검증해줘."`
3. `"재시도 한도(max_retries)를 초과했을 때 안전 폴백 객체를 반환하는 전략을 설명해줘."`

## 5. 핵심 체크리스트 & 실무 팁

- [ ] Self-Consistency는 단순 다수결 외에도 `vote_ratio`가 낮을 때 사람 검토(Human-in-the-loop)로 라우팅할 수 있는가?
- [ ] 재시도 루프는 반드시 **최대 횟수(max_retries)** 를 두어 무한 루프와 비용 폭주를 차단했는가?
- [ ] `ValidationError` 전체 트레이스가 아니라 **필드명 + 위반 사유만 압축**해 피드백 토큰을 절약하는가?
