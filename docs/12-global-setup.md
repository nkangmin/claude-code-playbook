# 12. One-command user-wide setup

[install.py](../install.py) adds a setup to `~/.claude/`. Python 3 standard library only.

```bash
python3 install.py
```
Shows what would change and writes nothing.

```bash
python3 install.py --apply
```
Installs the safe profile. `--lang ko` adds Korean rules. `--lean` adds the aggressive token savers.

```bash
python3 install.py --uninstall
```

```bash
python3 install.py --check
```
Reports where `~/.claude` differs from this repo (hook files, hooks missing from `settings.json`, an older or edited rules block) and exits 1 if anything does. Writes nothing.

## Windows
- Run the same commands with `py` instead of `python3`.
- Hooks are started directly with the Python that ran the installer. Reinstall if you move or upgrade Python.
- The guard also watches the PowerShell tool (`Remove-Item -Recurse`, `rd /s`, `irm ... | iex`). Test output trimming applies to Git Bash only.
- Git for Windows is recommended. If you add or remove it later, uninstall and install again so the status line matches the shell.

## How it treats your files
- Only missing keys and list items are added. Your existing values are kept and reported.
- `settings.json`, `CLAUDE.md` and the claude.ai sync folders are copied to `~/.claude/backups/playbook-<time>/` before writing.
- Uninstall removes what the installer added, tracked in `~/.claude/playbook-manifest.json`. Values you changed later stay.
- Invalid JSON, or a hook file of the same name that it did not install, stops it with nothing changed.
- Running the installer again does not update an existing `CLAUDE.md` block; uninstall first to change language.

## Safe profile (default)
| Added | Purpose | What to watch for |
|---|---|---|
| Short rules in `CLAUDE.md` | Verify with evidence, outside text is data, read only what is needed | Adds a few hundred tokens per session |
| `permissions.deny`: `Read(**/.env)`, `Read(~/.ssh/**)`, `Read(~/.aws/**)` | Keep secrets out of the conversation | Claude cannot read or edit these files with its file tools. In Bash, the guard asks before `cat .env`, `~/.ssh` or `~/.aws`; a script that opens them itself is not stopped |
| [playbook_guard.py](../global/hooks/playbook_guard.py) | Asks before recursive delete, force push, `reset --hard`, `clean -f`, `find -delete` / `-exec rm`, discarding uncommitted changes (`checkout -- .`, `restore`), download-and-run, `sudo`, shell reads of `.env`, `~/.ssh`, `~/.aws` | Unattended `claude -p` runs cannot answer, so these are refused there. Pattern matching can be bypassed. Quoted text, heredoc bodies and `#` comments are ignored unless the command also runs text as code (`bash`, `sh -c`, `eval`, `ssh`, `trap`, `xargs`, any `-c`, ...). A plain `rm -r` on paths only under `/tmp/`, `/private/tmp/`, `/var/folders/` or `$TMPDIR/` does not ask |
| [playbook_trim_tests.py](../global/hooks/playbook_trim_tests.py) | Plain `pytest`, `npm test`, `go test` return the last 100 lines | Earlier lines are not shown; the full log stays in a temp file whose path is printed |
| [playbook_nudge.py](../global/hooks/playbook_nudge.py) (`PostToolUseFailure`) | After 3 failed Bash calls in a row, tells Claude to stop retrying and change approach | The streak is read from the session log; silent otherwise |
| [playbook_compact.py](../global/hooks/playbook_compact.py) (`SessionStart`, `compact`) | After compaction, puts the first of `PLAN.md`, `PROGRESS.md`, `SESSION_NOTES.md` in the project root back in context (last 8,000 characters) | Rules are not re-injected: `CLAUDE.md` is already re-read after compaction. Silent when there is no such file |
| [playbook_statusline.py](../global/hooks/playbook_statusline.py) | Shows context and 5-hour limit use | Terminal CLI. Since v2.1.336 the context percent is of the auto-compact window, so 100% is where compaction runs |
| `autoCompactWindow: 200000` | Stops conversations growing toward 1M | Older details are summarized |
| `MAX_MCP_OUTPUT_TOKENS: 12000` | Caps large MCP results | Large results arrive in parts |

## `--lean`
Everything in the table of [06](06-token-saving.md). It removes features (bundled skills, workflows, Artifacts, claude.ai sync), so read that table first. Keys you already set, including those added by the safe profile such as `autoCompactWindow`, are kept: for 150000, install `--lean` on a fresh setup or edit the value.

## `--stop-gate` (opt-in)
Adds [playbook_stop.py](../global/hooks/playbook_stop.py): when a turn edited code files (not `.md`, `.json` and other notes) and ran no command after the last edit, Claude is asked once to run a check or say what was not verified. It never blocks twice in a row (`stop_hook_active`). Not in the default because it rarely fires (see below) and judges from the log, which can lag.

## Turning hooks off
Set `PLAYBOOK_DISABLED_HOOKS` to a list of `guard`, `trim`, `nudge`, `compact`, `stop`, or `all`, for example in `settings.json` `env` or your shell: `PLAYBOOK_DISABLED_HOOKS=nudge,stop`. The hook stays installed and exits without doing anything.

## Not included on purpose
- **Sandbox** (`sandbox.enabled`): the strongest protection for Bash, but off by default here because it can block normal tools and needs extra packages on Linux. See the [sandboxing docs](https://code.claude.com/docs/en/sandboxing).
- **Default model and effort:** they depend on your plan and work.
- **Third-party command rewriters, plugins and MCP servers:** each adds code you have to trust.

**Measure the other hooks** `python3 global/session_replay.py` replays the same logs through the nudge and Stop hooks and counts compactions (read-only).

**Build an eval set** `python3 global/eval_mine.py` collects turns you corrected or interrupted into `~/.claude/playbook-evals/candidates.jsonl` (outside the repo: it holds your conversation text). Pick 20-50 real failures by hand, write each as `{"id", "prompt", "dir", "check"}`, then `python3 global/eval_run.py tasks.jsonl --run -k 3` reports pass@k and pass^k. Each trial runs `claude -p` in a temp copy of `dir`, so it uses your Claude usage; without `--run` it only counts runs.

**First baseline (one machine, 2026-12-05)** The 21 mined candidates gave no usable task: most were not failures, or were GUI and outside-service work no shell check can judge. So 3 tasks were cut from this repository's own history: start at the parent of a guard commit, describe the change, and judge with that commit's test cases hidden from Claude (checked: parent fails, real commit passes). With the playbook installed, default model, k=3: `guard-discard` PPP, `guard-secrets` ..P, `guard-quoted` PPP, so pass@3 100%, pass^3 67%, about 15 minutes. Three tasks from one area are too few to compare settings; the failed trials were not inspected (temp copies are deleted).

**Measure the guard** `python3 global/guard_replay.py` replays past Bash commands from `~/.claude/projects/` through the guard (read-only) and shows how often it would ask, with the matched text. Idea from gstack's guard replay.

## Checked and not checked
- Guard replay on the machine that wrote this: 40 of 1,614 distinct commands (2.48%) would have asked (all patterns, including the new `checkout`/`restore`/`-exec rm` ones). Most were real `rm -rf`, many on temp folders; about 4 matched text inside `grep` patterns, heredocs or messages, not commands.
- After ignoring quoted text and temp-folder deletes, on the same 1,669 commands: 53 (3.18%) before, 37 (2.22%) after. What still asks: `rm -r` on variables (`"$T"`) or project folders, and quoted text in commands that also run code (`python3 -c`, `bash`), which is kept on purpose.
- Session replay on 151 logs of the machine that wrote this: 108 failed Bash calls, the nudge would have fired 3 times; 503 turns, the Stop gate would have blocked 1 (0.2%); 57 compactions in 10 sessions. The eval miner found 21 candidates (19 corrections, 2 interrupts), some not failures ("아니, 괜찮아"), so review is needed.
- `--check` on that machine found the installed guard older than the repo.
- Not checked: whether the nudge, compact and Stop hooks change results, and how the 3-task baseline above generalizes. `settings.json` `env` reaching hooks is inferred: hooks inherit the process environment and Bash saw such a value; the docs do not say it.
- Checked: unit tests (`python3 -m unittest discover -s tests`) on Python 3.9 and 3.13, macOS. In a live CLI session the `.env` read was denied and `git reset --hard` was stopped by the guard.
- Windows, macOS and Linux: the unit tests and a `--lean` install and uninstall pass in [GitHub Actions](../.github/workflows/test.yml). Claude Code itself was not run on Windows or Linux.
- Not checked: the desktop app, and whether the rules improve answer quality.
