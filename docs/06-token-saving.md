# 06. Saving tokens and managing limits

## Global settings (all sessions)

**Find the cause first** ([token_report.py](../templates/global/token_report.py)). On the machine measured, most input tokens came from a few very long conversations: 56% of all input was the part of each call above 200k tokens.

```bash
python3 templates/global/token_report.py
```
It prints daily calls, input and output tokens from `~/.claude/projects/`.

**Measured** (CLI, one machine, startup size only)
- First request: about 34,200 → 15,500 tokens. Repeated measurements vary by a few thousand.
- `/context` right after start: 23.8k → 11.4k. Compaction window: 1M → 150k.

**Estimate, not measured:** replaying past logs with a 200k window gave about 70% fewer input tokens. It leaves out the cost of compaction itself, and usage limits do not fall in the same proportion.

| Setting in [settings.json](../templates/global/settings.json) | What you give up |
|---|---|
| `autoCompactWindow: 150000` | Older details are summarized sooner |
| `disableBundledSkills` | `/code-review`, `/simplify`, `/loop`, `/schedule` and other bundled skills |
| `syncClaudeAiSkills`, `syncClaudeAiPlugins: false` | Skills and plugins synced from claude.ai (back up `~/.claude/skills/synced` first; the folder is removed) |
| `disableWorkflows`, `enableArtifact: false` | Workflows and Artifacts |
| `includeGitInstructions: false` | Built-in commit and PR guidance |
| `awaySummaryEnabled`, `autoDreamEnabled: false` | Session recap and background memory consolidation |
| `outputStyle: "Concise"` | Long explanations unless asked |
| `bashOutputMaxChars`, `MAX_MCP_OUTPUT_TOKENS`, `CLAUDE_CODE_FILE_READ_MAX_OUTPUT_TOKENS` | Large outputs arrive in parts |
| `CLAUDE_CODE_SUBAGENT_MODEL: haiku` | Possibly lower quality for subagents with no model of their own |

Prompt suggestions can also be turned off in the desktop app settings.

**Considered and not applied**
- Lower global effort or a Haiku default model: it can also change unattended project runs.
- Command-rewriting proxies such as rtk: they may clash with project guard hooks and allow lists.
- Turning off claude.ai connectors: almost no startup saving (5 tokens measured) and the connectors are lost.
- Turning off auto memory: stored project notes stop being read.
- Copying [claude-token-efficient](https://github.com/drona23/claude-token-efficient) whole: its own benchmark shows 4-12% less output, so only the relevant ideas went into `CLAUDE.md`.
- [ccusage](https://github.com/ryoppippi/ccusage): it measures rather than saves, and needs Node. `token_report.py` was used instead.
- Code intelligence (LSP) plugins: they need a separate language server; the effect was not checked.

**Habits**
- New topic, new session (`/clear`); use `/compact` in long ones.
- Name the files and the result you want; plan large tasks first.
- Keep screen-control tasks short; check `/context` and `/usage` now and then.
- For simple work, pick a lighter model and lower effort, and leave fast mode off.
- Use subagents and parallel sessions only when needed.
- Turn off connectors you are not using in that session.

**Undo**
1. Before merging, copy `~/.claude/settings.json`, `CLAUDE.md`, `skills/synced` and `plugins/synced` to a backup folder.
2. Restore `settings.json` and `CLAUDE.md` from the copies. This also reverts any later changes to them.
3. Delete `~/.claude/hooks/filter-test-output.sh` if you added it.
4. Change the output style and prompt suggestions back in the desktop app under Settings → Claude Code.

## Multi-agent rounds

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
