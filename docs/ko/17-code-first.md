# 17. 코드로 먼저 거르고, 필요한 에이전트만 부르기

**무엇** Python이 수집, 지표 계산, 후보 선택을 하고, 이번에 부를 에이전트 목록을 코드가 파일로 쓴다.

**왜** 볼 것이 없으면 모델 호출이 0번이다.

**어떻게** ([engine_filter.py](../../templates/agent-pipeline/scripts/engine_filter.py))
- `candidates()` → `agents(candidates)` → 동시에 부를 그룹의 목록. 비었으면 아무도 부르지 않는다.
- `data/engine_plan.md`에 적는다: "순서대로, 괄호 안은 동시에, **여기 없는 에이전트는 부르지 않는다**".
- 계산한 값을 후보 줄마다 붙여 에이전트가 다시 계산하지 않게 한다.
- 데이터가 오래됐으면 후보를 만들지 않는다.
- 끝난 뒤, 엔진 후보 밖의 제안은 코드가 거부한다.
- 엔진, 위험 프로필, 에이전트 구성은 일의 종류(모드)별 표로 둔다.
- 스크립트는 원자료가 아니라 답(개수, 경로, 판정)만 출력해 컨텍스트에 덜 들어가게 한다.

**예시** (템플릿 출력) `data/items.json` = `[{"id":"A","score":0.9},{"id":"B","score":0.4}]`일 때 `python3 scripts/engine_filter.py`가 쓰는 것:
```text
Agents to call (in order, parentheses run concurrently): (analyst) → (proposer) → (reviewer)
Do not call agents that are not listed here.
Candidates: [{"id": "A", "score": 0.9}]
```
`[]`이면 `none`을 출력하고, 라운드는 모델 호출 0번으로 끝난다.

**한계** 필터가 놓친 것을 에이전트는 볼 기회가 없다. 필터 기준을 주기적으로 검토한다.
