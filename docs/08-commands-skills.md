# 08. Slash commands and skills

**What** Turn repeated procedures into `.claude/commands/*.md` and run them as `/name`.

**How** ([commands](../templates/project/.claude/commands))
- Frontmatter: `description`, `argument-hint`, `model`. Arguments arrive in `$ARGUMENTS`.
- The body is a numbered procedure. Branch on script exit codes (e.g. 0 proceed, 10 repeat, 20 abort).
- End with an "Absolute rules" section. Start, stop, round, mode and post-mortem are each their own command. The post-mortem command only analyzes and executes no actions.
- For other tools, they were ported to `.agents/skills/<name>/SKILL.md` (frontmatter `name`, `description`).
- Keep an `AGENTS.md` with the same content as `CLAUDE.md` so every tool reads it.

**Limits** Copies drift apart when only one side is edited. Commands are instructions and enforce nothing.
