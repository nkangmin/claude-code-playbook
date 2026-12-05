# SESSION_NOTES (2026-12-05 handoff, 5)

## 1. Request and constraints
- `/문서` · `/document` switches tools to the docs kind; `/코딩` · `/code` to the coding kind. Each turns that kind's connectors, plugins and skills on and the other kind's off. Skills are not fixed; each run uses find-skills and keeps only official ones (owner in trusted_owners, installs >= 1000), one per purpose, at most 8.
- `/코딩` has a language step (`/파이썬`, `/C#` ...) parsed by `toolkit/lang.py`.
- Constraints: answer in Korean; verify before reporting; minimal changes; tests for branching/parsing; release with `python3 tools/release.py "..."`; never type passwords or tokens; no `-y`/`--bypass-audit` on skill installs; changing claude.ai account settings needs the user's yes each time. Auto mode refuses `launchctl setenv` and Keychain writes, so the user runs those.

## 2. State
- GitHub token: fine-grained, no expiry, in Keychain `github-pat`. `~/.zshrc` exports it; LaunchAgent `~/Library/LaunchAgents/local.github-pat-env.plist` sets it for apps at login.
- Plugin `github@claude-plugins-official` installed and connected as nkangmin.
- claude.ai "파일 생성 및 편집" is off.
- `~/.claude/toolkit.json`: `coding.plugins` = [github@claude-plugins-official], coding connectors [], "GitHub" not in `keep`.
- `switch.py` enables/disables plugins via `claude plugin`, and turns off skills in `installed` that this kind did not pick.
- `pick.py --official` prints only `package@skill installs` for official results (`official_min_installs`, default 1000); the four commands (both copies) use it so searches add little context.
- `~/.claude/settings.json` (backup `settings.json.bak-20261205`): bashOutputMaxChars=6000, env MAX_MCP_OUTPUT_TOKENS=6000, CLAUDE_CODE_FILE_READ_MAX_OUTPUT_TOKENS=8000, CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=50.
- All 11 `autoCompactWindow` entries in `~/.claude/settings.json` raised 150000 → 400000. With CLAUDE_AUTOCOMPACT_PCT_OVERRIDE=50, compaction still fires near 200k; remove or raise that override to use the full 400k.
- `SESSION_NOTES.md` at repo root is git-excluded (`.git/info/exclude`); the tracked copy is `docs/SESSION_NOTES.md`.

## 3. Pushed (main == origin/main, working tree clean)
- a13aa18 1.7.0: toolkit switches skills by task kind (switch.py)
- 2214d39 /문서 and /코딩 commands switch skills, plugins, connectors, account skills
- 7c836c7 find-skills picks skills afresh each run
- daf9065 switch.py turns off installed skills not picked
- 7da003c /코딩 language step (/파이썬, /C# ...)
- 0b432a2 pick.py --official compact output
- Version stays 1.7.0 (no release cut since).

## 4. Verified
- unittest discover OK; `install.py --check` matches.

## 5. Not verified
- None of the four commands has been run for real end to end.
- LaunchAgent not tested after a reboot.

## 6. Improvement ideas (not started; user picks)
1. Real end-to-end run of the four commands
2. Framework words like `/spring`
3. Cap on skill count when several languages are given
4. Show current mode in the status line
5. Auto-check connectors and account settings
6. Cache of picked skills
7. Short summary of audit results
8. `/기본` command to reset
9. Tests for the above

## 7. How to resume
1. Read this file. `git status -sb` should show main...origin/main clean.
2. Check tests: `python3 -m unittest discover -s tests`.
3. Ask the user which item in section 6 to do (none picked yet).
4. Release only when asked: `python3 tools/release.py "..."`.
