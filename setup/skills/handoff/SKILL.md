---
name: handoff
description: Write SESSION_NOTES.md so a fresh session can continue this work
disable-model-invocation: true
---
Write or update SESSION_NOTES.md in the project root with these sections, short and factual:
1. Request and constraints (the user's words where possible).
2. Decisions made, each with its reason.
3. Files changed.
4. How it was verified: exact commands and results.
5. Not verified.
6. Next steps, in order, specific enough for someone who did not see this session.
No secrets, no raw tool output. Then tell the user: start a new session and say "Read SESSION_NOTES.md and continue with the next step."
