# 08. Skills (slash commands)

**What** Turn repeated procedures into `.claude/skills/<name>/SKILL.md` and run them as `/name`. The older `.claude/commands/<name>.md` still works; a skill folder can also hold scripts.

**How** ([skills](../../templates/agent-pipeline/.claude/skills))
- Frontmatter: `name`, `description`, `argument-hint`, `model`. Add `disable-model-invocation: true` to procedures that act (round, post-mortem) so only a person starts them. Arguments arrive in `$ARGUMENTS`.
- The body is a numbered procedure. Branch on script exit codes (e.g. 0 proceed, 10 repeat, 20 abort).
- End with an "Absolute rules" section. Start, stop, round, mode and post-mortem are each their own command. The post-mortem command only analyzes and executes no actions.
- Other tools read `.agents/skills/`; Claude Code does not, so keep the `.claude/skills/` copy as the source.
- For other tools, keep the rules in `AGENTS.md` and put `@AGENTS.md` in `CLAUDE.md` (an import) instead of a second copy.
- Check the config itself: broken frontmatter or a hook path that does not exist fails quietly. Linters such as [agnix](https://github.com/agent-sh/agnix) exist; the unit tests here cover the hooks.

**Example** Start of [round/SKILL.md](../../templates/agent-pipeline/.claude/skills/round/SKILL.md): numbered steps that branch on exit codes, then absolute rules.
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
For any project, `/team` (size the task and propose agents) `/handoff` (handoff note) and `/kit-init` (a short, verified project CLAUDE.md) are in [templates/basic](../../templates/basic).

**Limits** Copies drift apart when only one side is edited. Skills are instructions and enforce nothing.
