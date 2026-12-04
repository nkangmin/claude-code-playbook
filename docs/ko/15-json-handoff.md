# 15. 단계 사이에 JSON 넘기기

**무엇** 에이전트는 정해진 모양의 JSON 객체 하나로 답하고, 다음 단계는 대화 기록이 아니라 그 JSON과 파일 경로만 받는다.

**왜** 컨텍스트가 쌓이지 않고, 코드가 답을 읽고 검사할 수 있다.

**어떻게**
```json
{"agent":"reviewer","verdict":"APPROVED|VETO","violations":["..."],"reason":"150 characters max"}
```
- 정의 파일에 스키마와 함께 "이것만 돌려준다"를 적고, reason 필드는 150자로 제한한다. 재시도는 한 번.
- 스크립트가 기록한다: 크기 제한, 에이전트 ID 확인, JSON 문법 확인, 그리고 저장([pass_step.py](../../templates/agent-pipeline/scripts/pass_step.py)).
- 지켜보지 않는 `claude -p`에서는 `--output-format json --json-schema '<schema>'`가 답을 `structured_output`에 돌려준다. 모델이 거절하면 없으니 쓰기 전에 있는지 확인한다.
- 큰 JSON은 명령 인자 대신 stdin(heredoc)으로 넘겨 따옴표 문제를 피한다.

**예시** (템플릿 출력)
```bash
echo '{"agent":"analyst","verdict":"APPROVED"}' | python3 scripts/pass_step.py analyst   # 종료 0, data/steps/analyst.json에 저장
echo 'not json' | python3 scripts/pass_step.py analyst                                  # "Rejected: not JSON", 종료 1
```

**한계** "스키마를 따르라"는 지시일 뿐이다. 중요한 필드는 코드에서 다시 검사한다.
