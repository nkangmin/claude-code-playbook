# 14. Agent organization and role separation

**What** One file per role in `.claude/agents/`. Coordinator → analysis → debate (for/against) → decision → verification → execution → report, plus agents for development checks, monitoring and outside paperwork.

**Why** If one agent proposes, approves and executes, it ends up reviewing itself.

**How**
- The proposer, the vetoer, the executor and the reporter are different agents.
- Layout of a definition file: frontmatter (`name`, `description`, `model`, `tools`) + `Mission` / `Output JSON schema` / `Specific rules` / `Common rules`.
- Minimal tools: analysts get `Read` only, judging and execution get `Read, Bash`, the web collector gets only `WebSearch, WebFetch` (no files, no terminal).
- Independent analyses are called in parallel in one go. Monitors run one per target (with an upper bound).
- Subagents can now spawn their own, up to three layers below the main conversation. Here the **main session** still coordinates through a skill, so each step's JSON comes back to code; nesting is a choice, not a need.
- Other frontmatter worth knowing: `disallowedTools`, `permissionMode`, `maxTurns`, `skills`, `mcpServers`, `hooks`, `memory`, `effort`, `isolation: worktree`, `background`. Check the [subagents docs](https://code.claude.com/docs/en/sub-agents) for your version.
- A finder → critic → judge chain, each in a clean context, keeps a reviewer from inheriting the proposer's reasoning ([defending-code reference harness](https://github.com/anthropics/defending-code-reference-harness)).
- Which model each role gets: [12](12-model-selection.md).

**Example** A vetoer that can read and run one script, nothing else ([reviewer.md](../../templates/agent-pipeline/.claude/agents/reviewer.md)):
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

**Limits** More agents mean more call cost and more files to maintain. Whether more roles give better quality was not measured here. Anthropic's research system reports 90.2% better results than a single agent on its own eval, at about 15× the tokens of a chat: worth it only when the task is broad and valuable.

Template: [agents](../../templates/agent-pipeline/.claude/agents)
