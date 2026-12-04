# 14. 에이전트 조직과 역할 분리

**무엇** `.claude/agents/`에 역할마다 파일 하나. 조율 → 분석 → 토론(찬/반) → 결정 → 검증 → 실행 → 보고, 그리고 개발 점검, 감시, 외부 서류 작업용 에이전트.

**왜** 한 에이전트가 제안하고 승인하고 실행하면 결국 자기를 리뷰하게 된다.

**어떻게**
- 제안자, 거부권자, 실행자, 보고자는 서로 다른 에이전트다.
- 정의 파일 구성: frontmatter(`name`, `description`, `model`, `tools`) + `Mission` / `Output JSON schema` / `Specific rules` / `Common rules`.
- 도구는 최소로: 분석가는 `Read`만, 판단과 실행은 `Read, Bash`, 웹 수집기는 `WebSearch, WebFetch`만(파일도 터미널도 없음).
- 독립 분석은 한 번에 병렬로 부른다. 감시자는 대상마다 하나(상한 있음).
- 서브에이전트는 이제 메인 대화 아래 세 단계까지 자기 서브에이전트를 만들 수 있다. 여기서는 여전히 **메인 세션**이 스킬로 조율해 각 단계의 JSON이 코드로 돌아오게 한다. 중첩은 선택이지 필요가 아니다.
- 알아둘 다른 frontmatter: `disallowedTools`, `permissionMode`, `maxTurns`, `skills`, `mcpServers`, `hooks`, `memory`, `effort`, `isolation: worktree`, `background`. 버전별로 [subagents 문서](https://code.claude.com/docs/en/sub-agents)를 확인한다.
- 찾는 이 → 비판자 → 판정자 사슬을 각자 깨끗한 컨텍스트에서 돌리면, 리뷰어가 제안자의 추론을 물려받지 않는다([defending-code reference harness](https://github.com/anthropics/defending-code-reference-harness)).
- 역할마다 어떤 모델을 줄지는 [12](12-model-selection.md).

**예시** 읽기와 스크립트 하나 실행만 할 수 있는 거부권자([reviewer.md](../../templates/agent-pipeline/.claude/agents/reviewer.md)):
```markdown
---
name: reviewer
description: Vetoer that checks the action plan with code
model: opus
tools: Read, Bash
---
## Mission
Run `python3 scripts/verdict.py data/proposal.json` and pass the result on unchanged.
## Output JSON schema (return only this)
{"agent":"reviewer","verdict":"APPROVED|VETO","violations":[],"reason":"150 characters max"}
```

**한계** 에이전트가 많을수록 호출 비용과 관리할 파일이 는다. 역할이 많을수록 품질이 나은지는 여기서 측정하지 않았다. Anthropic의 리서치 시스템은 자체 평가에서 단일 에이전트보다 90.2% 나은 결과를, 채팅의 약 15배 토큰으로 냈다고 보고한다. 넓고 값진 일에만 그만한 가치가 있다.

템플릿: [agents](../../templates/agent-pipeline/.claude/agents)
