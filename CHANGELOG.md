# Changelog

Versions follow the plugin version in `setup/.claude-plugin/plugin.json`. Dates are when the change was pushed.

## 1.2.0 (2026-12-05)
- **Read guard hook:** stops a Read of a text file over 20 KB without offset or limit and asks for a search and a range; `limit` reads it whole on purpose. Replay estimate 7.3% of tool-result characters on one machine; in a small test 150k and 194k tokens with it, 191k and 262k without.
- **web-reader agent** (sonnet): web pages come back as an answer of at most 10 lines with sources; one rule line points web reading at it.
- **tools/output_replay.py:** shows where tool output goes in your own main-session logs and estimates both savings.
- Not added: wrapping all Bash commands. Claude Code already saves large Bash output to a file with a 2 KB preview (tested), so the leak was reading that file back whole, which the read guard covers.

## 1.1.0 (2026-12-05)
- **Plugin:** the plugin now also ships the searcher, implementer and reviewer agents and the `/team`, `/handoff` and `/kit-init` skills (copies of `templates/basic`, kept equal by a test).
- **`/kit-init`:** writes a project CLAUDE.md of at most 15 lines from commands it actually ran; never overwrites an existing one.
- **Guard:** catches `git -C x push -f`, `+refspec` and remote-branch deletes, `stash drop`/`clear`, `branch -D`, `bash <(curl ...)`, `curl | python`, `dd of=/dev/...`, `mkfs`, `shred`, `shutil.rmtree`, `rsync --delete`, and secrets under absolute home paths, `.gnupg`, `.netrc`, Docker and `gh`. Quotes are parsed in one pass, `bash` or `-c` written only inside a heredoc body no longer forces a full check, and any command substitution (`$(`, backtick) outside single quotes does. False alarms on 2,331 real commands: 5.53% → 3.73%. Bypass corpus: 68 of 80 risky forms ask; 12 known misses listed. A fresh opus review found 8 regressions in a first draft; all are fixed and in the corpus.
- **Evals:** three more hard tasks (semver ranges, exact money parsing, atomic inventory); `eval_run.py --vanilla` runs without `~/.claude` for a kit on/off comparison; model comparison (haiku, sonnet, opus) recorded in docs 12.
- **Installer:** a file that already matched the template before install is no longer recorded as installed, so `--uninstall` leaves it; unknown manifest keys are ignored.

## 1.0.0 (2026-12-05)
- Renamed to claude-code-starter-kit: `setup/`, `tools/`, `templates/basic`, `templates/agent-pipeline`, `evals/`, Korean docs, plugin and marketplace, docs checker in CI.
- Task-sized agent teams: two rule lines, three agents, `/team`, `install.py --agents`, eight token-saving dispatch rules.

## Before 1.0 (2026-11-29 to 2026-12-05)
- One-command user setup with `--check` and `--uninstall`, Bash guard with replay, test-output trimming, nudge, compact and Stop hooks, token report, eval runner, agent-pipeline template, Windows support, docs 01-20.
