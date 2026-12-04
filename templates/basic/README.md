# Basic project template

Copy into the root of any project (merge with files you already have), then fill in the `<...>` lines in `CLAUDE.md`.

| File | What it does | Docs |
|---|---|---|
| `CLAUDE.md` | A short starting point: only what the code does not say | [02](../../docs/en/02-writing-claude-md.md) |
| `.claude/settings.json` | Edits without asking; secret files cannot be read | [04](../../docs/en/04-permissions-sandbox.md) |
| `.claude/agents/searcher.md` | haiku, read-only: wide searches, short summary back | [12](../../docs/en/12-model-selection.md) |
| `.claude/agents/implementer.md` | sonnet: one independent part, its own files, runs its tests | [12](../../docs/en/12-model-selection.md) |
| `.claude/agents/reviewer.md` | sonnet (opus for risky diffs), read-only: fresh review of the diff against the spec | [03](../../docs/en/03-review-and-verification.md) |
| `.claude/skills/team/SKILL.md` | `/team <task>` sizes the task, picks the cheapest team, escalates a model tier only on failed tests | [12](../../docs/en/12-model-selection.md) |
| `.claude/skills/handoff/SKILL.md` | `/handoff` writes SESSION_NOTES.md for the next session | [05](../../docs/en/05-sessions-handoff.md) |
| `.gitignore` | Keeps secrets and personal files out of git | |

The user-wide guard and rules come from `install.py` at the repository root, not from this template.
