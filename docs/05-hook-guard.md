# 05. 훅 가드와 권한

**무엇** `PreToolUse` 훅이 Bash 명령을 실행 전에 검사하고, `permissions.allow/deny` 가 두 번째 층이 됩니다.

**왜** "하지 마" 라는 지시와 달리 훅은 실제로 막습니다.

**어떻게** ([guard_hook.py](../templates/project/scripts/guard_hook.py), [settings.json](../templates/project/.claude/settings.json))
- stdin 의 JSON 에서 `tool_input.command` 를 읽습니다. **exit 2 = 차단**(exit 1 은 차단이 아님).
- 오류가 나면 차단(fail-closed). 실행 자체가 실패할 때를 위해 `|| exit 2` 를 붙입니다.
- 차단 예: 비밀 파일, 토큰 캐시, `rm -rf`, `curl`/`wget`, 승인 파일.
- allow 는 `Bash(python scripts/x.py*)` 처럼 스크립트 단위로 좁게. 명령 파일에도 "Bash 는 `python scripts/...` 한 줄만" 이라고 써야 허용 목록과 맞습니다.

**시험**
```bash
echo '{"tool_input":{"command":"cat .env"}}' | python3 scripts/guard_hook.py; echo $?
```
`2` 가 나와야 합니다.

**한계** `Bash` 만 검사하며, 정규식은 변형 명령으로 우회될 수 있습니다. 보안 경계가 아니라 실수 방지 장치로 보고, 파일 권한·샌드박스·deny 를 함께 씁니다. 템플릿의 `.env` 규칙은 넓어서 오탐이 있을 수 있습니다.
