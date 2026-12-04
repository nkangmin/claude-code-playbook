# 08. 스킬 (슬래시 명령)

**무엇** 반복하는 절차를 `.claude/skills/<name>/SKILL.md`로 만들어 `/name`으로 실행한다. 예전 `.claude/commands/<name>.md`도 아직 동작한다. 스킬 폴더에는 스크립트도 넣을 수 있다.

**어떻게** ([skills](../../templates/agent-pipeline/.claude/skills))
- frontmatter: `name`, `description`, `argument-hint`, `model`. 행동하는 절차(round, post-mortem)에는 `disable-model-invocation: true`를 넣어 사람만 시작하게 한다. 인자는 `$ARGUMENTS`로 들어온다.
- 본문은 번호 붙인 절차. 스크립트 종료 코드로 갈린다(예: 0 진행, 10 반복, 20 중단).
- 끝에 "절대 규칙" 절을 둔다. 시작, 중지, 라운드, 모드, 사후 분석은 각각 별도 명령이다. 사후 분석 명령은 분석만 하고 아무 행동도 실행하지 않는다.
- 다른 도구는 `.agents/skills/`를 읽지만 Claude Code는 읽지 않는다. 원본은 `.claude/skills/` 쪽에 둔다.
- 다른 도구를 위해 규칙은 `AGENTS.md`에 두고, `CLAUDE.md`에는 두 번째 사본 대신 `@AGENTS.md`(가져오기)를 넣는다.
- 설정 자체를 확인한다. 깨진 frontmatter나 없는 훅 경로는 조용히 실패한다. [agnix](https://github.com/agent-sh/agnix) 같은 린터가 있고, 여기서는 단위 테스트가 훅을 덮는다.

**예시** [round/SKILL.md](../../templates/agent-pipeline/.claude/skills/round/SKILL.md)의 앞부분: 종료 코드로 갈리는 번호 절차, 그리고 절대 규칙.
```markdown
---
name: round
disable-model-invocation: true
description: One round of agent work
argument-hint: "[round]"
---
0. If `python3 scripts/usage_gate.py` exits with 10, stop.
1. Run `python3 scripts/engine_filter.py` and read `data/engine_plan.md`. Call only the listed agents. If there are none, finish.
...
## Absolute rules
- Never overturn a VETO or skip the check.
```
일반 프로젝트용 `/team`(작업 크기 판단과 에이전트 구성 제안)과 `/handoff`(인계 노트), `/kit-init`(확인한 명령으로 짧은 프로젝트 CLAUDE.md)는 [templates/basic](../../templates/basic)에 있다.

**한계** 한쪽만 고치면 사본끼리 어긋난다. 스킬은 지시일 뿐 아무것도 강제하지 않는다.
