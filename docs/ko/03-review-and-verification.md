# 03. 리뷰와 검증

**무엇** 일을 시작하기 전에 "완료"가 무엇인지 정하고, 작성자가 아닌 무언가가 확인하게 하고, 가능하면 그 확인을 프로그램으로 만든다.

**왜** 코드를 쓴 모델은 그 코드가 맞다고 스스로를 설득한 추론도 썼다. 새 리뷰어는 그 추론을 보지 않았고, 테스트에는 추론이 없다([best practices](https://code.claude.com/docs/en/best-practices)).

**누가 무엇을 정하나** ([16](16-code-veto.md)과 같은 생각을 일상 작업에)
| 질문 | Claude가 정함 (흔들릴 수 있음) | 강제됨 (흔들리지 않음) |
|---|---|---|
| 끝났나? | 자기 요약, 근거 요청 | 테스트, 타입 검사, `Stop` 훅, CI |
| 무엇을 건드려도 되나? | `CLAUDE.md`의 지시 | deny 규칙, 샌드박스, 훅([11](11-hook-guard.md), [04](04-permissions-sandbox.md)) |
| 얼마나 써도 되나? | effort 수준 | `-p`의 `--max-turns`, `--max-budget-usd`([19](19-unattended-runs.md)) |
| 누가 병합하나? | 맡기면 안 됨 | 브랜치 보호와 사람 |

**어떻게**
1. **한 문장보다 큰 일은 명세부터.** 짧은 `SPEC.md`(동작, 한계, 건드리지 말 것)가 작성자와 리뷰어에게 같은 목표를 준다.
2. **고치기 전에 실패하는 테스트를 요구한다.**

| 이렇게 말하는 대신 | 이렇게 |
|---|---|
| "로그인 버그 고쳐" | "세션이 만료된 뒤 로그인이 실패해. `src/auth/`의 토큰 갱신을 봐. 이 문제로 실패하는 테스트를 먼저 쓰고 고쳐." |
| "날짜 선택기 추가해" | "`widgets/TimePicker.tsx` 패턴을 따라. 월 보기, 연도 넘기기, 새 라이브러리 없이." |

3. **새 컨텍스트에서 리뷰한다.** `/code-review`는 대화를 본 적 없는 서브에이전트에서 diff를 리뷰한다. 또는 읽기 전용 도구만 가진 리뷰어 서브에이전트를 쓴다. 이 제한은 Claude Code가 강제한다:
```markdown
---
name: spec-reviewer
description: Reviews a diff against SPEC.md
tools: Read, Grep, Glob
---
Compare the diff with SPEC.md. Report only gaps that affect correctness. Skip style.
```
   "Skip style"은 남긴다. 문제를 찾으라는 리뷰어는 늘 뭔가를 찾는다.
4. **"완료"를 프로그램으로.** 종료 코드 2로 끝나는 `Stop` 훅은 stderr를 돌려보내고 Claude가 계속 일하게 한다. 문서의 예:
```json
{"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "pnpm tsc --noEmit 1>&2 || exit 2"}]}]}}
```
   도구 호출 없이 여덟 번 연속 막히면 턴은 그래도 끝난다. 이 저장소의 순한 버전 `install.py --stop-gate`는 코드를 고친 뒤 명령을 하나도 안 돌렸을 때 한 번만 막는다([13](13-install.md)). 과거 기록으로 재보면 턴의 0.2%에서 걸렸다.
5. **화면은 화면으로 확인.** UI 작업에는 시안 옆 스크린샷이나 브라우저 확인(예: Playwright MCP 서버, [07](07-mcp.md))을 요구하고, 그림을 믿기 전에 페이지 글자를 읽는다.

**한계** 리뷰어와 테스트는 찾는 것만 찾는다. 계획을 읽는 일을 대신하지 않는다. 새 리뷰가 자기 리뷰보다 버그를 더 찾는지는 여기서 측정하지 않았다. [Anthropic은](https://www.anthropic.com/research/harness-design-long-running-apps) 별도 평가자를 비판적으로 만드는 편이 생성자를 그렇게 만드는 것보다 쉬웠다고 보고한다([20](20-evidence.md)).
