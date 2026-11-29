# 11. 무인 실행·작업 기록·안전 게시

**무인 실행** ([run_headless.py](../templates/project/scripts/run_headless.py))
- `claude -p` 에 `--tools`, `--allowedTools`, `--disallowedTools` 를 명시합니다. 권한 우회 옵션은 쓰지 않습니다.
- `.claude/**`, `scripts/**`, 비밀·승인 파일의 수정을 막아 스스로 규칙을 고치지 못하게 합니다.
- 부모 세션의 `CLAUDE*`·`ANTHROPIC*` 환경변수를 지우고 시작합니다(그 변수로 인증하는 환경이면 조정).
- 시간 제한을 두고, 백그라운드 작업은 한 번에 하나.
- 웹 조작 화면이 있다면 위험을 줄이는 동작만 항상 허용하고, 위험을 늘리는 승인은 넣지 않습니다.

**작업 기록** ([worklog.py](../templates/project/scripts/worklog.py)) 시작·끝을 한 줄씩. `--test` 는 테스트를 돌리고 결과를 남깁니다. 비밀은 적지 않습니다.

**안전 게시** ([publish.py](../templates/project/scripts/publish.py)) 테스트 → 커밋 → **이력 전체**(지운 파일 포함)와 작성자 검사 → 푸시. 걸리면 값은 찍지 않고 파일과 규칙만 알립니다.

**한계** 패턴 검사는 모르는 형식의 비밀을 못 잡습니다. 새 파일은 `.gitignore` 를 먼저 확인하고, 한 번 올라간 비밀은 폐기·재발급해야 합니다.
