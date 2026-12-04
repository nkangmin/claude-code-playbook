# 02. Writing CLAUDE.md

**What** A short file of rules Claude cannot work out by reading the code, loaded into every session.

**Why** Every line is read on every turn and competes with the task. Research on context files found they did not generally raise task success and added over 20% inference cost; they helped with non-standard practices ([20](20-evidence.md)). So: few lines, only what is not obvious.

**Where it lives** ([memory docs](https://code.claude.com/docs/en/memory))
| File | Scope |
|---|---|
| `~/.claude/CLAUDE.md` | You, all projects (the installer adds its block here, [13](13-install.md)) |
| `./CLAUDE.md` or `./.claude/CLAUDE.md` | The project, shared through git |
| `./CLAUDE.local.md` | You, this project; add to `.gitignore` |
| `CLAUDE.md` in a subfolder | Loaded only when Claude touches files there |
| `.claude/rules/*.md` with `paths:` | Loaded only for matching files ([09](09-memory.md)) |

Files from the working folder and every parent load at start, root first. `@docs/x.md` imports another file (paths relative to the importing file, up to four hops). `/init` drafts a first version; `/memory` lists what is loaded.

**What to put in, what to leave out**
- In: build and test commands, conventions that differ from the defaults, rules that must always hold, where things are when it is not obvious.
- Out: anything Claude finds by reading the repository. Ask "Could it find this by reading the code?" and "Would it actually go and look?" Keep each file under 200 lines.
- A rule that must never break does not belong here at all: use a hook or a deny rule ([11](11-hook-guard.md)). Adding "IMPORTANT" to an ignored rule rarely fixes it; the file is too long or the rule needs enforcing.

**Start from verified commands** `/kit-init` (in [templates/basic](../../templates/basic/.claude/skills/kit-init/SKILL.md), the plugin and `install.py --agents`) reads the project's manifests and CI, runs the test command once, and writes at most 15 lines: commands marked passed, failed or not run, plus only the rules a newcomer would get wrong. An existing CLAUDE.md is never overwritten; it shows a diff instead. Unlike the built-in `/init`, every command line says whether it was run. On a small eval project it wrote 6 lines, ran the suite and a single test, and noted that the retry code really sleeps and tests must patch it.

**Example: before and after**
```markdown
# Bad: 4 lines the model knows or can read
This is a FastAPI project using PostgreSQL.
Write clean, readable code. Follow best practices.
The routes are in app/routes/.
IMPORTANT: ALWAYS write tests!!!
```
```markdown
# Good: only what it cannot guess
- Tests: `make test` (needs `docker compose up db` first; plain pytest fails on fixtures).
- Money is integer cents everywhere; never float.
- Do not edit `migrations/` by hand; run `make migration name=...`.
```
The global rules in [setup/CLAUDE.en.md](../../setup/CLAUDE.en.md) follow the same idea: 10 behavior rules, no project facts, the most important first (models follow earlier instructions better, [20](20-evidence.md)).

**Maintain it** When Claude repeats a mistake, add one line; when a line stops mattering, delete it. Review it like code: in git, with the change that made it necessary.

**Limits** Whether a given line changes behavior is not measured here. Test a rule by watching for the mistake it targets in the next few sessions, and remove it if nothing changes.
