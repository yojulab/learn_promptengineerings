# ch02_classic_multiturn_window_rule_eval

## 1. 단원 학습 목표 & 아키텍처 위치

- 멀티턴 대화 버퍼(`role`/`content`)와 고정 턴 슬라이딩 윈도우(Fixed-turn Sliding Window)를 구현합니다.
- 시스템 메시지를 고정 유지하면서 오래된 대화를 절단할 때 발생하는 **장기 맥락 망각(Early-Turn Loss)** 을 측정합니다.
- 키워드·금지어·길이·포맷 기반의 결정론적 규칙 체크리스트 자동 채점기를 설계합니다.

## 2. 아키텍처 / 파이프라인 다이어그램 (Mermaid)

```mermaid
flowchart LR
    A["멀티턴 대화 로그 (user / assistant)"] --> B["Sliding Window Buffer (System Pin + 최근 K턴)"]
    B --> C["응답 생성 시뮬레이터"]
    C --> D["Rule Checklist Scorer (키워드 / 금지어 / 길이)"]
    D --> E["합격률 & 초기 턴 손실 리포트"]
```

## 3. 디렉터리 및 소스 파일 구조

| 파일 | 설명 |
| :--- | :--- |
| `01_beginner.py` | 슬라이딩 윈도우 버퍼 및 키워드 체크리스트 최소 채점기 |
| `02_expert.py` | Pydantic 기반 평가 규칙, 윈도우 크기별 기억 보존율 비교 및 리포트 |
| `lab_minimal.ipynb` | Beginner vs Expert 비교 실행 노트북 |
| `test_ch02.py` | 윈도우 크기 불변식, 시스템 프롬프트 보존, 규칙 채점 테스트 |

## 4. 실습 방식 & 실행 명령어

### Docker 실행
```bash
cd dockers && ./run.sh exec app python chapters/ch02_classic_multiturn_window_rule_eval/01_beginner.py
cd dockers && ./run.sh exec app python chapters/ch02_classic_multiturn_window_rule_eval/02_expert.py
cd dockers && ./run.sh exec app pytest chapters/ch02_classic_multiturn_window_rule_eval -v
```

### 로컬 실행
```bash
PYTHONPATH=. /tmp/lecture_venv/bin/python chapters/ch02_classic_multiturn_window_rule_eval/01_beginner.py
PYTHONPATH=. /tmp/lecture_venv/bin/python chapters/ch02_classic_multiturn_window_rule_eval/02_expert.py
PYTHONPATH=. /tmp/lecture_venv/bin/pytest chapters/ch02_classic_multiturn_window_rule_eval -v
```

### AI CLI 실습 프롬프트 예시
1. `"ch02 02_expert.py에서 window_turns=2일 때 초기 제약 조건이 왜 탈락하는지 출력으로 확인해줘."`
2. `"규칙 채점기에 정규식 포맷(JSON/번호 목록) 가중치 항목을 하나 추가해줘."`
3. `"슬라이딩 윈도우 대신 요약 메모리(Summary Buffer)를 쓰면 토큰 수가 어떻게 줄어드는지 설계해줘."`

## 5. 핵심 체크리스트 & 실무 팁

- [ ] 시스템 프롬프트는 슬라이딩 윈도우 절단 대상에서 **항상 제외(Pin)** 했는가?
- [ ] `user`/`assistant` 턴 쌍이 깨지지 않도록 `window_turns * 2` 단위로 슬라이싱하는가?
- [ ] 규칙 기반 평가는 비용 0으로 빠르지만 의미적 패러프레이즈를 놓치므로 LLM-as-a-Judge(`learn_MCPs` ch04)와 병행한다.
