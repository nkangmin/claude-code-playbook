---
name: team
description: Size the task and propose which agents and models to use before starting
argument-hint: "[task]"
---
Task: $ARGUMENTS

1. Size it: easy (one place, clear fix, easy to undo), medium (several files, clear goal) or hard (unclear goal, design choices, risky or irreversible, many independent parts). A small change to auth, money or data deletion counts as hard.
2. Propose the team in a short table:
   - Easy: no subagents.
   - Medium: you do it; wide searches go to `searcher` (haiku).
   - Hard: a plan first; independent parts to `implementer` (sonnet), each with its own files; `reviewer` (opus) checks the diff in a fresh context; tests decide "done".
3. If this session's model is too light for a hard task, say so and suggest `/model opusplan` (or `opus`).
4. Wait for the user's OK, then start. Never give two implementers the same file.
