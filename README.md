# Claude Code & Agent Playbook

Techniques that were actually applied while building a multi-agent paper-trading project, generalized with the domain logic removed.

**For** people who already use Claude Code and want fewer wrong turns, fewer tokens and guardrails that hold, without installing Node, daemons or outside services.

**In 30 seconds**
- One command adds 10 short working rules, a Bash guard, test-output trimming and a few hooks to `~/.claude`, with a preview, `--check` and a clean undo ([12](docs/12-global-setup.md)).
- The docs explain the daily loop, CLAUDE.md, parallel work and MCP, then the multi-agent patterns: rules enforced by code, not prompts.
- Numbers appear only where they were measured on a real machine, with the method ([13](docs/13-evidence.md)). Installer and hooks are tested in CI on macOS, Windows and Linux.

**Find what you need**
| Problem | Read |
|---|---|
| Claude builds the wrong thing or says "done" too early | [14](docs/14-daily-workflow.md), [18](docs/18-review-and-verification.md) |
| Too many permission prompts, or worried about what runs unattended | [20](docs/20-permissions-sandbox.md) |
| Losing work between sessions, or one session got too long | [19](docs/19-sessions-handoff.md) |
| Rules in CLAUDE.md get ignored, or the file keeps growing | [15](docs/15-writing-claude-md.md), [05](docs/05-hook-guard.md) |
| Hitting usage limits or long sessions get slow | [06](docs/06-token-saving.md) |
| A dangerous command ran, or might | [05](docs/05-hook-guard.md), [12](docs/12-global-setup.md) |
| Several changes at once, or one change over many files | [16](docs/16-parallel-work.md) |
| Connecting a database, tracker or browser | [17](docs/17-mcp.md) |
| Building a pipeline of agents that must not overrule hard limits | [01](docs/01-organization.md) → [04](docs/04-code-first.md), [11](docs/11-operations.md) |

**Reading order** New to Claude Code: 14, 15, 18, 20, 12, 06. Building agents: 01–05, then 07–11. Skeptical of a claim: 13.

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
| 14 | [The daily loop: plan, change, check, commit](docs/14-daily-workflow.md) |
| 15 | [Writing CLAUDE.md](docs/15-writing-claude-md.md) |
| 16 | [Working in parallel](docs/16-parallel-work.md) |
| 17 | [MCP servers: when and how](docs/17-mcp.md) |
| 18 | [Review and verification](docs/18-review-and-verification.md) |
| 19 | [Sessions: resume, fork and hand off](docs/19-sessions-handoff.md) |
| 20 | [Permission modes, auto mode and sandbox](docs/20-permissions-sandbox.md) |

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
