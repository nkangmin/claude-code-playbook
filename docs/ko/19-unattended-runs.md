# 19. 무인 실행, 작업 기록, 안전한 공개

**무인 실행** ([run_headless.py](../../templates/agent-pipeline/scripts/run_headless.py))
- `claude -p`에 `--tools`, `--allowedTools`, `--disallowedTools`를 명시한다. 권한 우회 옵션은 절대 쓰지 않는다.
- `.claude/**`, `scripts/**`, 비밀·승인 파일 수정을 막아 실행이 자기 규칙을 바꾸지 못하게 한다.
- 부모 세션의 `CLAUDE*`, `ANTHROPIC*` 환경 변수를 지우고 시작한다(그것으로 인증하는 환경이면 조정).
- 시간 제한을 두고, 백그라운드 작업은 한 번에 하나. 턴(`--max-turns`, best practices에 문서화되어 있지만 `--help`에는 없음)과 API 과금이면 비용(`--max-budget-usd`)도 제한한다. 결과에 `error_max_turns`나 `error_max_budget_usd`가 나온다.
- `--permission-prompts none`은 물어야 하는 것을 모두 거부한다(v2.1.259+). v2.1.302부터 `-p`는 Manual 모드로 시작한다. CLI 2.1.332에서 확인.
- `--bare`는 훅, 스킬, `CLAUDE.md`를 건너뛰어 가드가 빠지므로 여기서는 쓰지 않는다.
- 긴 실행: 진행 상황을 파일에 쓰고 단계마다 커밋해, 다음 실행(또는 다시 시작하는 감독 스크립트)이 거기서 시작하게 한다.
- 웹 제어 화면이 있다면 위험을 줄이는 행동만 허용하고, 위험을 키우는 승인은 두지 않는다.

**반복 실행** ([scheduled tasks](https://code.claude.com/docs/en/scheduled-tasks)) 열린 세션 안에서 `/loop 5m check the deploy`는 정해진 간격으로 프롬프트를 반복하고, `/loop check the deploy`는 간격을 Claude가 고른다. 이것은 그 세션 안에서만 살고 30일 뒤 만료된다. 노트북을 닫아도 살아야 하는 실행은 클라우드 예약 작업, 데스크톱 예약 작업, GitHub Actions, 또는 `run_headless.py`를 부르는 cron을 위와 같은 제한으로 쓴다.

**작업 기록** ([worklog.py](../../templates/agent-pipeline/scripts/worklog.py)) 시작과 끝에 한 줄씩. `--test`는 테스트를 돌리고 결과를 기록한다. 비밀 없음.

**안전한 공개** ([publish.py](../../templates/agent-pipeline/scripts/publish.py)) 테스트 → 커밋 → **기록 전체**(지운 파일 포함)와 작성자 검사 → 푸시. 걸리면 값은 절대 보여주지 않고 파일과 규칙만 알린다.

**예시**
```bash
python3 scripts/run_headless.py "/round 1"
```
`Read,Write,Bash,Agent`만으로 `claude -p`를 돌리고, `data/proposal.json`만 고치게 허용하고, `.env`, `.claude/**`, `scripts/**` 수정을 막고, 턴을 40으로 제한하고, 확인창을 거부한다. 먼저 내 버전의 `claude --help`로 옵션을 확인한다.

**한계** `rate_limit_event`([10](10-token-saving.md))는 안정된 약속이 아닐 수 있다. `/usage`와 상태 표시줄의 `rate_limits`가 문서화된 대안이다. 패턴 검사는 모르는 형식의 비밀을 잡지 못한다. 새 파일은 먼저 `.gitignore`를 확인하고, 한 번이라도 푸시된 비밀은 폐기하고 다시 발급한다.
