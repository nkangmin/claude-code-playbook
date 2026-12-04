# 10. Delegating work to other AI tools

**What** Hand only simple paperwork (copying headlines, schedules, source links) and translation to other AI CLIs (Codex, Antigravity).

**How**
- Send only public identifiers and a date range. Never project files, keys or internal strategy.
- Run from an empty folder outside the project, with minimal environment variables and file/terminal tools turned off. Never use options that skip permissions.
- Do not rely on the tool's sandbox alone. In the original, one CLI could read files outside the working folder with just `--sandbox`, so macOS `sandbox-exec` was used to block personal folders, and the tool was not called when blocking was impossible.
- Copy only the fixed fields from results. Drop opinion and recommendation fields, and remove dead links (404/410).
- Results are reference material only: they are not wired into the execution path and nothing waits for them.
- On hitting a limit, a Claude agent takes over and says so. No purchases.

**Example** What goes out and what comes back:
```text
Sent:     "List public headlines about ITEM1 from 2026-11-01 to 2026-11-30 with source links."
Kept:     {"date": "...", "headline": "...", "url": "..."}   (only these fields, dead links removed)
Dropped:  any "opinion", "recommendation" or "you should" text
```

**Limits** A model that invents nonexistent links was excluded. A live link does not confirm that the content is true. What you send to an external service cannot be taken back.
