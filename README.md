# Claude Code & Agent Playbook

Techniques that were actually applied while building a multi-agent paper-trading project, generalized with the domain logic removed.

## Quick start (user-wide setup)
macOS and Windows (Claude Code itself not yet run on Windows); needs Python 3, git and [Claude Code](https://code.claude.com/docs/en/setup) (this repository does not install it). On Windows, type `py` where you see `python3`.

Installing Claude Code itself, if you do not have it. macOS or Linux:

```bash
curl -fsSL https://claude.ai/install.sh | bash
```
Windows PowerShell:

```powershell
irm https://claude.ai/install.ps1 | iex
```
Then run `claude` once and log in.

```bash
git clone https://github.com/nkangmin/claude-code-playbook
```
```bash
cd claude-code-playbook
```
Preview (writes nothing):
```bash
python3 install.py
```
Install (add `--lang ko` for Korean rules):
```bash
python3 install.py --apply
```
Undo:
```bash
python3 install.py --uninstall
```
Read [what it changes](docs/12-global-setup.md) before installing.

## Core principles
1. **Code decides what passes; agents use judgment.** A rule that must never be broken does not live only in a prompt.
2. **If there is nothing to ask, don't call the model.** Code handles calculation, collection and waiting.
3. **Grant only what the role needs.** Narrow the model, tools and readable files per role.
4. **Text from outside is data, never instructions.**

## Documents
| # | Technique |
|---|---|
| 01 | [Agent organization and role separation](docs/01-organization.md) |
| 02 | [Passing JSON between steps](docs/02-json-handoff.md) |
| 03 | [A veto decided by code](docs/03-code-veto.md) |
| 04 | [Filter with code first, call only the agents you need](docs/04-code-first.md) |
| 05 | [Hook guards and permissions](docs/05-hook-guard.md) |
| 06 | [Saving tokens and managing limits](docs/06-token-saving.md) |
| 07 | [Model selection and fallback](docs/07-model-selection.md) |
| 08 | [Slash commands and skills](docs/08-commands-skills.md) |
| 09 | [Memory](docs/09-memory.md) |
| 10 | [Delegating work to other AI tools](docs/10-other-ai.md) |
| 11 | [Unattended runs, work logs and safe publishing](docs/11-operations.md) |
| 12 | [One-command user-wide setup](docs/12-global-setup.md) |
| 13 | [What the setup is based on](docs/13-evidence.md) |

## Using the templates
- Copy what is in `templates/project/` to the root of a new project and fill in the `<...>` placeholders. Merge with existing files instead of overwriting them.
- For `~/.claude/`, use [install.py](docs/12-global-setup.md); its files are in `global/`.
- After copying a hook, always test it yourself ([05](docs/05-hook-guard.md)).

## Updating this repository
```bash
python3 scripts/publish.py "what changed"
```
It commits, scans the whole history for secrets, and pushes only if the scan passes.

## Caveats
- Effect figures are given only where they were measured. Everything else is design intent whose effect was not measured.
- CLI options and setting keys are usage examples as of writing. They can differ between versions, so check the official docs and `--help`.

## License
[MIT](LICENSE)
