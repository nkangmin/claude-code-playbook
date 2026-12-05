---
description: Switch tools to document work (writing, reports, slides, spreadsheets); turn coding tools off
argument-hint: [task]
---
Switch this session's tools to the `docs` kind, then start on the task, if any: $ARGUMENTS

1. Pick skills fresh every time; the kind's skill list is not fixed. Run find-skills searches covering each main area of the task above (or of docs work in general if there is none): `npx skills find "<query>" </dev/null | python3 ~/.claude/skills/toolkit/pick.py --official` (prints only official results, one short line each). Choose every result that fits the task, is official (its owner, the part of `package` before `/`, is in `trusted_owners` in `~/.claude/toolkit.json`) and widely used (`installs` >= `official_min_installs` in the same file, default 1000). Keep at most 8: one skill per distinct need (drop overlapping ones), most installs first. Skip the rest. Install the ones not yet installed under /toolkit's rules (`consent.install`, audit on, never `-y` or `--bypass-audit`) and read each new SKILL.md. Then set `kinds.docs.skills` in `~/.claude/toolkit.json` to the chosen skills and add new names to `installed`.
2. Run `python3 ~/.claude/skills/toolkit/switch.py docs --apply` and read its JSON. It turns this kind's skills and plugins on and other kinds' off (skills move between `~/.claude/skills/` and `~/.claude/skills-off/`; plugins via `claude plugin enable|disable`).
3. Connectors: turn `connectors_on` on and `connectors_off` off with the app's connector switch (load `mcp__ccd_connectors__set_session_connector_enabled` with ToolSearch). Where there is no switch, name them for `/mcp`.
4. Account skills (`account_skills_on` / `account_skills_off`): docx, pdf, pptx and xlsx have no switch of their own; they follow claude.ai Settings > Capabilities > "파일 생성 및 편집" (it turns all claude.ai Skills on or off). Read its state in the built-in browser. If it is off, ask once to turn it on (it is an account setting), then switch it on.
5. Report in one short table which skills were found and chosen (with installs), what went on and off, any `plugin_errors`, and that moved skills and plugins load from the next session.
