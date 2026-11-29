# 06. Saving tokens and managing limits

**Measured** Input tokens per round went from 38,270 to 13,721 (about 64% less). A full real round was not measured. The contribution of each item below was not measured separately either.

**How**
- Keep `CLAUDE.md` short: "details are in docs/, read them only when needed".
- Call only the agents you need ([04](04-code-first.md)) and pass only JSON between steps ([02](02-json-handoff.md)).
- Block web and MCP for agents, restrict which files they read, cap output length, retry once.
- Code does the waiting, monitoring and repeating. The model never waits or polls.
- For unattended calls, drop unneeded tool definitions with `--strict-mcp-config` and `--tools`.
- Global instructions: [CLAUDE.md](../templates/global/CLAUDE.md) — read only the needed parts, read screens as text first, minimal subagents, short answers, compaction instructions.
- Global settings: [settings.json](../templates/global/settings.json) — caps on file reads and MCP output, default subagent model, a hook that trims test output ([filter-test-output.sh](../templates/global/filter-test-output.sh), needs `jq`).

**Managing usage limits** ([usage_gate.py](../templates/project/scripts/usage_gate.py))
- Read utilization and reset time from `rate_limit_event` in `--output-format stream-json --verbose`.
- At the threshold (0.97 in the original), start no new work and wrap up.
- The original checked with `claude -p /usage` before each round (uses no model tokens).

**Limits** The event format may not be a documented contract; if it changes, reading fails silently. The original carries on when it cannot read it (fail-open).
