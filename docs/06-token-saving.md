# 06. 토큰 절약과 한도 관리

**측정값** 라운드 입력 토큰 38,270 → 13,721 (약 64% 감소). 실제 전체 라운드는 측정하지 않았습니다. 아래 항목별 기여분도 따로 재지 않았습니다.

**어떻게**
- `CLAUDE.md` 는 짧게, "세부는 docs/ 에, 필요할 때만 읽기".
- 부를 에이전트만 부르기([04](04-code-first.md)), 단계 간 JSON 만 전달([02](02-json-handoff.md)).
- 에이전트의 웹·MCP 차단, 읽을 파일 제한, 출력 길이 제한, 재시도 1회.
- 대기·감시·반복은 코드가 합니다. 모델이 기다리거나 폴링하지 않습니다.
- 무인 호출은 `--strict-mcp-config` 와 `--tools` 로 불필요한 도구 정의를 뺍니다.
- 전역 지침: [CLAUDE.md](../templates/global/CLAUDE.md) — 필요한 부분만 읽기, 화면은 글자로 먼저, 서브에이전트 최소, 짧은 답, 요약 지침.
- 전역 설정: [settings.json](../templates/global/settings.json) — 파일 읽기·MCP 출력 상한, 기본 서브에이전트 모델, 테스트 출력 줄이기 훅([filter-test-output.sh](../templates/global/filter-test-output.sh), `jq` 필요).

**한도 관리** ([usage_gate.py](../templates/project/scripts/usage_gate.py))
- `--output-format stream-json --verbose` 의 `rate_limit_event` 에서 사용률과 갱신 시각을 읽습니다.
- 임계값(원본은 0.97)에 닿으면 새 일을 시작하지 않고 마무리합니다.
- 원본은 라운드 전에 `claude -p /usage` 로 확인했습니다(모델 토큰 미사용).

**한계** 이벤트 형식은 문서로 보장된 계약이 아닐 수 있어 바뀌면 조용히 못 읽습니다. 원본은 못 읽으면 계속 진행(fail-open)합니다.
