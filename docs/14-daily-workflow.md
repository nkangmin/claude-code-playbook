# 14. The daily loop: plan, change, check, commit

**What** One task per session: look and plan first, change only after the plan is agreed, end every change with a check Claude runs itself, then commit.

**Why** The two most common ways a session goes wrong are building the wrong thing and saying "done" when it is not. A plan catches the first, a check catches the second ([best practices](https://code.claude.com/docs/en/best-practices)).

**How**
1. **Look and plan without editing.** Start in plan mode with `claude --permission-mode plan`, or press `Shift+Tab` until the status bar shows plan mode. Claude reads and proposes; nothing is edited until you approve.
2. **Say what it cannot see.** Constraints outside the repository (a deadline, a customer, a file you will not let it touch) go in the first prompt.
3. **Give it a check to run.** A test file, a build exit code, a linter, a script that diffs output against a fixture, or a screenshot next to the mockup. Put it in the prompt: "run the auth tests after, and keep going until they pass."
4. **Ask for evidence, not a claim.** The report should show the command it ran and its output. The global rule "Verify before reporting" ([12](12-global-setup.md)) asks for this every time.
5. **Commit at each working step.** Git is the undo that covers everything; checkpoints do not (below).

**Example prompt**
```text
Add rate limiting to POST /login: 5 tries per IP per minute, then 429.
Don't touch the session code. Plan first and wait for my OK.
After the change, run `pytest tests/test_login.py` and show me the output.
```

**Steering**
- `Esc` stops Claude mid-action and keeps what was done so far.
- After two failed corrections, run `/clear` and write one better prompt that folds in what you learned, instead of a third correction.
- Long session, new topic: `/clear`. Same topic but the context is full: `/compact keep the API changes and the test commands` (say what to keep). The installer's compact rules and `SessionStart` hook do the same automatically ([09](09-memory.md)).
- `/context` shows what fills the window; `/context all` also lists loaded memory files.

**Habits you can drop** (from the official [best practices](https://code.claude.com/docs/en/best-practices))
- "IMPORTANT" or capitals on a rule: plain wording works; a rule that must hold goes in a hook ([15](15-writing-claude-md.md)).
- "think harder", "be thorough": set the effort level instead.
- "keep going until done, don't be lazy": say `continue` when a run stops short; use a `Stop` hook for a real finish line ([18](18-review-and-verification.md)).
- A subagent "for a better answer": it is not smarter; it helps for parallel work and fresh review, and costs tokens.

**Checkpoints** ([checkpointing](https://code.claude.com/docs/en/checkpointing))
- Every prompt makes one. `/rewind` (or `Esc` twice on an empty prompt) restores code, conversation or both, or summarizes from a point.
- Not restored: files changed by Bash commands (that Claude had not already edited), subagent edits, symlinked files. Snapshots keep the 100 most recent per session and are swept about 30 days later (`cleanupPeriodDays`).
- So checkpoints are for "undo the last few turns"; git is for everything else.

**Limits** Plan mode costs a turn or two on small, obvious edits; skip it when the diff fits in one sentence. A check only proves what it checks: a passing test on the wrong behavior is still wrong, so read the plan.
