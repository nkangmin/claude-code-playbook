# 11. Unattended runs, work logs and safe publishing

**Unattended runs** ([run_headless.py](../templates/project/scripts/run_headless.py))
- Pass `--tools`, `--allowedTools` and `--disallowedTools` to `claude -p` explicitly. Never use permission bypass options.
- Block edits to `.claude/**`, `scripts/**` and secret or approval files so the run cannot change its own rules.
- Start after removing the parent session's `CLAUDE*` and `ANTHROPIC*` environment variables (adjust if your environment authenticates through them).
- Set a time limit and run one background job at a time.
- If there is a web control screen, always allow only actions that reduce risk, and put no risk-increasing approvals on it.

**Work log** ([worklog.py](../templates/project/scripts/worklog.py)) One line at start and end. `--test` runs the tests and records the result. No secrets.

**Safe publishing** ([publish.py](../templates/project/scripts/publish.py)) Test → commit → scan the **entire history** (including deleted files) and authors → push. On a hit, it reports only the file and rule, never the value.

**Limits** Pattern scanning cannot catch secrets in unknown formats. Check `.gitignore` first for new files, and revoke and reissue any secret that has ever been pushed.
