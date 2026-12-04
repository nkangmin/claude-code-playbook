# Contributing

Thanks for helping. This kit stays small on purpose, so read this first.

**Rules for changes**
- Python standard library only. No Node, daemons, outside services or API keys.
- A new rule, hook or setting needs a reason a reader can check: a measurement (with the method), or an official doc link. Add the source to [docs/en/20-evidence.md](docs/en/20-evidence.md).
- Logic with branches, parsing or security gets a test in `tests/`.
- Keep `setup/CLAUDE.en.md` and `setup/CLAUDE.ko.md` in step, and English and Korean docs in step (a note in the PR is fine if you can only write one).
- No personal paths, emails or secrets; `python3 tools/release.py` scans for them.

**Before a pull request**
```bash
python3 -m unittest discover -s tests
```
```bash
python3 tools/check_docs.py
```
The second one also checks the command-line flags of `claude` used in the docs against your installed CLI.

**Reports that help most**
- A guard false alarm or a miss: the exact command, what the guard did, what it should have done.
- A doc that is out of date: the page, the line, and the official doc or `--help` output that shows it.
- A measurement from your own machine (for example `python3 tools/guard_replay.py` or `python3 tools/token_report.py`), with your OS and Claude Code version.

By contributing you agree your work is released under the [MIT License](LICENSE).
