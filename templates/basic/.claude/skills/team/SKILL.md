---
name: team
description: Size the task and run it with the cheapest team that keeps quality, escalating only on failed tests
argument-hint: "[task]"
---
Task: $ARGUMENTS

**1. Size it** easy (one place, clear fix, easy to undo), medium (several files, clear goal) or hard (unclear goal, design choices, risky or irreversible, several independent parts). A small change to auth, money, data deletion or concurrency counts as hard.

**2. Pick the team** and show it as a short table, then wait for the user's OK on hard tasks:
- Easy: no subagents. Do it, run the test, done.
- Medium: do it yourself (coupled edits are cheapest in one context). Wide searches go to `searcher`. Tests decide; no LLM review.
- Hard: plan first and write PROGRESS.md (one line per part: owner, files, test command, status). Independent parts with separate files go to `implementer`; coupled parts stay with you. After all parts pass, `reviewer` checks the diff against the spec: dispatch it with `model: opus` if the diff touches auth, money, data loss or concurrency, otherwise leave its default.
- If this session's model is too light to plan a hard task, say so and suggest `/model opusplan`.

**3. Dispatch rules**
- Agent names: `searcher`, `implementer`, `reviewer`; with the starter-kit plugin they are `starter-kit:searcher` and so on. If none is defined, use a general-purpose subagent with the same model and brief.
- Always pass `model` explicitly; never let a cheap role inherit an expensive session model.
- The brief is the goal, owned files, test command and constraints. Never paste conversation history or file contents; give paths.
- Never give two implementers the same file. At most 4 at once.

**4. Escalate on evidence, not on feeling** If a part comes back BLOCKED or its tests fail after its own two fixes, re-dispatch it once with the next model up (haiku → sonnet → opus) and the failing output. If opus also fails, stop and ask the user. Record each escalation in PROGRESS.md.

**5. Finish** Run the full test suite yourself. Report STATUS per part, the test command and result, escalations, and what was not verified.
