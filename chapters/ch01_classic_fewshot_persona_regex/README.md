# ch01_classic_fewshot_persona_regex

## 1. 단원 학습 목표 & 아키텍처 위치

- Zero-shot과 Few-shot 프롬프트 템플릿의 구조적 차이를 구현하고 비교합니다.
- 페르소나 및 출력 제약(Persona Constraint) 지시문을 템플릿으로 조합합니다.
- 정규식(Regex) 기반 엔티티·포맷 추출기의 동작과 **엣지케이스 파싱 실패(오타, 전각/구두점, 포맷 변형)** 를 정량적으로 분석합니다.

아키텍처상 Part 3-1(LLM 4일차)의 **출발점(Classic Baseline)** 으로, 이후 `ch03`의 Structured Outputs(Pydantic v2 + 자가 치유)가 왜 필요한지 근거를 제공합니다.

## 2. 아키텍처 / 파이프라인 다이어그램 (Mermaid)

```mermaid
flowchart LR
    A["원본 사용자 텍스트"] --> B["Prompt Builder (Zero/Few-shot + Persona)"]
    B --> C["오프라인 모의 LLM 응답"]
    C --> D["Regex Entity Extractor (날짜/이메일/금액)"]
    D --> E["파싱 성공률 & 실패 원인 리포트"]
```

## 3. 디렉터리 및 소스 파일 구조

| 파일 | 설명 |
| :--- | :--- |
| `01_beginner.py` | Zero/Few-shot 템플릿 조합 및 기본 Regex 추출 최소 예제 |
| `02_expert.py` | Pydantic 검증·엣지케이스 실패 분류·다중 패턴 폴백 분석기 |
| `lab_minimal.ipynb` | Beginner vs Expert 비교 실행 노트북 |
| `test_ch01.py` | 템플릿 구조·파싱 성공률·실패 검출 불변식 테스트 |

## 4. 실습 방식 & 실행 명령어

### Docker 실행
```bash
cd dockers && ./run.sh exec app python chapters/ch01_classic_fewshot_persona_regex/01_beginner.py
cd dockers && ./run.sh exec app python chapters/ch01_classic_fewshot_persona_regex/02_expert.py
cd dockers && ./run.sh exec app pytest chapters/ch01_classic_fewshot_persona_regex -v
```

### 로컬 실행
```bash
PYTHONPATH=. /tmp/lecture_venv/bin/python chapters/ch01_classic_fewshot_persona_regex/01_beginner.py
PYTHONPATH=. /tmp/lecture_venv/bin/python chapters/ch01_classic_fewshot_persona_regex/02_expert.py
PYTHONPATH=. /tmp/lecture_venv/bin/pytest chapters/ch01_classic_fewshot_persona_regex -v
```

### AI CLI 실습 프롬프트 예시
1. `"ch01 01_beginner.py의 Few-shot 예시를 3개로 늘리고 출력 키가 유지되는지 비교해줘."`
2. `"ch01 02_expert.py에서 금액 표기(₩, 만원, USD) 파싱 실패 케이스를 2개 추가하고 원인 태그를 분류해줘."`
3. `"Regex 추출 결과를 Pydantic 스키마로 감쌀 때 어떤 필드가 가장 먼저 검증 오류를 내는지 요약해줘."`

## 5. 핵심 체크리스트 & 실무 팁

- [ ] Few-shot 예시는 입력-출력 구분자(`###`)를 통일해 모델이 형식을 모방하도록 설계했는가?
- [ ] 페르소나 지시문에 **금지 규칙(Negative Constraint)** 과 **출력 포맷 계약**을 함께 넣었는가?
- [ ] 정규식은 정상 포맷에는 빠르지만 **비정형·오타·다국어 표기**에서 급격히 깨지므로 반드시 실패율(Failure Rate)을 계측한다.
