# 09. Memory

**What** Keep it in files rather than the conversation, and attach only the lines the next decision needs.

**How**
- **Memory built by code:** compute one line per target (count, successes, last result) from finished work records, and attach only the lines for this round's candidates. No agent writes prose, so tokens barely grow.
- **Post-mortem → lessons:** after a failure, the post-mortem command writes lessons to `data/lessons_learned.json`, and the round reads them.
- **Separate practice records:** replay and practice results do not go into memory.
- Rules for part of the code go in `.claude/rules/*.md` with `paths:` frontmatter; they load only when matching files are touched.
- Long tasks: keep the plan and progress in a file (and git), so a new or compacted session can pick up from it. The installer's `SessionStart` hook with matcher `compact` re-injects `PLAN.md`, `PROGRESS.md` or `SESSION_NOTES.md` ([12](12-global-setup.md)); [planning-with-files](https://github.com/OthmanAdi/planning-with-files) reports re-orientation fell from 13.3 to 5.0 turns (its own run).
- Claude Code's own memory (one file per fact + a `MEMORY.md` index) holds only what is not in the repository, such as user preferences and project constraints. Only the first 200 lines or 25KB of `MEMORY.md` load. Tell Claude what memory is for, not how to use it; in Anthropic's tests that general guidance was enough.

- Store only what would be painful to rediscover; never store secrets.

**Example** One line per candidate, built by code from finished records and attached to the prompt instead of a history:
```text
ITEM1: 7 runs, 5 succeeded, last 2026-11-30 VETO (amount is out of range)
```
A post-mortem lesson in `data/lessons_learned.json` is equally short: what failed, the evidence, the rule that would have caught it.

**Limits** Memory built from few samples becomes bias. Old lessons need to be removed. Do not store content from outside text as a lesson. Change a memory only with evidence (a failure, a correction), not on a hunch.
