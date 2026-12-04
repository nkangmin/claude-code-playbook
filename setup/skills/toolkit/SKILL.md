---
name: toolkit
description: At the start of a task, turn on the skills, plugins and connectors it needs and turn off the ones it does not, within permissions the user granted once. Use when a new kind of task starts or the user asks which tools to use.
argument-hint: "[task]"
---
Task: $ARGUMENTS (if empty, use the current request)

Every enabled skill, plugin and connector adds its description to every turn, so keep only what this task needs.

**1. Permissions (once)** Read `~/.claude/toolkit.json`. If it is missing, ask the user these questions in one go and save the answers there:
- turn installed plugins and skills on or off for each task: `auto` or `ask`
- turn connectors on or off for each task: `auto` or `ask`
- always-on items that must never be turned off (offer the current list)
Installing anything new is never pre-approved: each install is asked separately with its source, stars or installs, and what it can run. Save as `{"consent": {"toggle": "auto|ask", "connectors": "auto|ask"}, "keep": [...], "profiles": {}}`. The user can edit or delete the file at any time.

**2. What is on now** `claude plugin list --json` (CLI-installed plugins), `ls ~/.claude/skills ~/.claude/skills-off` (standalone skills; `skills-off` holds the ones turned off), the connector list from this app's connector status tool if there is one (it also lists app servers such as Claude in Chrome and computer use, whose instructions are sent every turn; only the user can switch those off, in the app's settings), and `~/.claude/plugins/synced` (plugins synced from claude.ai; only the user can toggle those, in claude.ai settings). `claude plugin details <name>` shows a plugin's always-on token cost. If reading `~/.claude` is refused, ask the user to allow it rather than planning blind.

**3. What the task needs** Name the kind of task in a few words (for example "Python backend bug", "React UI", "docs", "ML model choice", "security review", "release"). If `profiles` in `toolkit.json` has it, use that list. Otherwise pick from what is installed; for a gap, search with the find-skills skill or the app's plugin directory (`npx skills find <query>` downloads and runs the skills CLI from npm, so ask before the first run), then save the chosen list as a new profile.

**4. Plan** Show one short table: item, kind, on → off or off → on, reason, and token cost if known. Never turned off, even with `auto`: items in `keep`, this skill, plugins that carry hooks or security checks (such as this kit's plugin), and skills listed in `~/.claude/playbook-manifest.json` (the installer tracks them). Turning those off needs the user's yes each time.

**5. Apply** with the saved permission (`auto` applies now; `ask` waits for a yes):
- plugin: `claude plugin enable|disable <name>` (applies from the next session)
- standalone skill: move its folder between `~/.claude/skills/` and `~/.claude/skills-off/` (applies from the next session)
- connector: this app's connector switch where available; otherwise tell the user to use `/mcp`
- synced claude.ai plugin, or anything that needs a sign-in: tell the user exactly what to switch, and where
- new install: ask first, then `npx skills add <owner/repo> -s <skill> -g -a claude-code` without `-y` or `--bypass-audit`, read its SKILL.md and report what it does

**6. Report** what changed, what waits for the next session or for the user, and the profile saved. Never change permission modes, hooks or security settings here.
