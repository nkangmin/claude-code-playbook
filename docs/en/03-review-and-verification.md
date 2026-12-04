# 03. Review and verification

**What** Decide what "done" means before the work starts, let something other than the author check it, and make the check a program wherever possible.

**Why** A model that wrote the code also wrote the reasoning that convinced it the code is right. A fresh reviewer has not seen that reasoning; a test has no reasoning at all ([best practices](https://code.claude.com/docs/en/best-practices)).

**Who decides what** (same idea as [16](16-code-veto.md), applied to everyday work)
| Question | Claude decides (can drift) | Enforced (cannot drift) |
|---|---|---|
| Is it done? | Its own summary, a request for evidence | Tests, typecheck, a `Stop` hook, CI |
| What may it touch? | Instructions in `CLAUDE.md` | Deny rules, sandbox, hooks ([11](11-hook-guard.md), [04](04-permissions-sandbox.md)) |
| How much may it spend? | Effort level | `--max-turns`, `--max-budget-usd` with `-p` ([19](19-unattended-runs.md)) |
| Who merges? | Nobody should let it | Branch protection and a person |

**How**
1. **Spec first for anything bigger than one sentence.** A short `SPEC.md` (behavior, limits, what not to touch) gives both the writer and the reviewer the same target.
2. **Ask for a failing test before the fix.**

| Instead of | Try |
|---|---|
| "fix the login bug" | "Login fails after the session times out. Look at token refresh in `src/auth/`. Write a test that fails because of it, then fix it." |
| "add a date picker" | "Follow the pattern in `widgets/TimePicker.tsx`. Month view, pages between years, no new libraries." |

3. **Review in a fresh context.** `/code-review` reviews the diff in a subagent that never saw the conversation. Or give a reviewer subagent read-only tools, which Claude Code enforces:
```markdown
---
name: spec-reviewer
description: Reviews a diff against SPEC.md
tools: Read, Grep, Glob
---
Compare the diff with SPEC.md. Report only gaps that affect correctness. Skip style.
```
   Keep "skip style": a reviewer asked to find problems always finds some.
4. **Make "done" a program.** A `Stop` hook that exits with 2 sends its stderr back and keeps Claude working. The documented example:
```json
{"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "pnpm tsc --noEmit 1>&2 || exit 2"}]}]}}
```
   After eight blocks in a row with no tool call between them, the turn ends anyway. This repository's milder version, `install.py --stop-gate`, blocks once when code was edited and no command ran since ([13](13-install.md)); measured on past logs it would have fired on 0.2% of turns.
5. **Screens need a screen check.** For UI work ask for a screenshot next to the mockup, or a browser check (for example the Playwright MCP server, [07](07-mcp.md)), and read the page text before trusting a picture.

**Limits** A reviewer and a test only catch what they look for; neither replaces reading the plan. Whether fresh review finds more bugs than self-review was not measured here; [Anthropic reports](https://www.anthropic.com/research/harness-design-long-running-apps) a separate evaluator was easier to make critical than the generator ([20](20-evidence.md)).
