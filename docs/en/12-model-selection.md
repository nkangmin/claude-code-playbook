# 12. Choosing models and agent teams

**What** Decide how big a task is before starting, then pick the coordinator's model, whether to use subagents at all, and which model each one gets.

**Why** The most capable model on everything is slow and spends your limits; the lightest model on everything fails hard tasks. Subagents are not smarter than the main session: they help with parallel reads and with review by someone who did not write the code, and each one spends its own tokens ([best practices](https://code.claude.com/docs/en/best-practices), [sub-agents](https://code.claude.com/docs/en/sub-agents)).

**Step 1: size the task**
| Size | Signs | Team |
|---|---|---|
| Easy | One place, the fix is clear, easy to undo | No subagents. The main session does it |
| Medium | Several files, the goal is clear | Main session does it; wide searches go to a `haiku` subagent so file dumps stay out of context |
| Hard | Unclear goal, design choices, risky or irreversible, many independent parts | Plan first ([01](01-daily-workflow.md)), then the team below |

Size by risk as well as size: a one-line change to auth or money is hard.

**Step 2: the coordinator (main session)**
- The coordinator plans, splits the work, reads results and decides. Its model is the one you start with (`/model`, `claude --model`, or `model` in settings); it cannot switch itself mid-task, so pick at the start.
- `opusplan` uses `opus` while in plan mode and `sonnet` for execution ([model config](https://code.claude.com/docs/en/model-config)): a good default for work that mixes design and routine edits.
- `opus` for hard work throughout; `fable` for the hardest and longest tasks if your plan has it; `sonnet` for most everyday coding (the official costs page: Sonnet "handles most coding tasks well"; keep Opus for architecture and multi-step reasoning).

**Step 3: the hard-task team**
| Role | Model | Effort | Tools | Why |
|---|---|---|---|---|
| Searcher (find files, read logs, summarize) | `haiku` | `low` | Read, Grep, Glob | Cheap reads; only the summary comes back |
| Implementer, one per independent part | `sonnet` | `medium` | Read, Edit, Bash | Good at code, cheaper than opus. Separate files each, or a worktree each ([06](06-parallel-work.md)) |
| Reviewer (fresh context) | `opus` | `high` | Read, Grep, Glob | Judgment matters most here, and it has not seen the author's reasoning ([03](03-review-and-verification.md)) |
| Judge of "done" | No model | | Tests, typecheck, CI | Cannot be talked into a pass ([16](16-code-veto.md)) |

Ready-made definitions: [templates/basic/.claude/agents](../../templates/basic/.claude/agents). `/team` in the same template asks Claude to size the task and propose this layout before starting.

**The rule that does it automatically** The installer's rules include one line that asks Claude to size every task and build the team above ([setup/CLAUDE.en.md](../../setup/CLAUDE.en.md)); it suggests `/model opusplan` when the session model is too light.

**Setting models** ([sub-agents](https://code.claude.com/docs/en/sub-agents))
- In an agent file: `model: haiku | sonnet | opus | fable | inherit` or a full id, and `effort: low | medium | high | xhigh | max` (levels depend on the model).
- Order when several are set: the `model` the main session passes when it calls the agent, then the file's `model`, then `CLAUDE_CODE_SUBAGENT_MODEL`, then the main session's model. `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` makes the variable win over everything (v2.1.257+).
- Built-in agents: Explore uses the parent's model (on subscription accounts it runs on `opus`), Plan and general-purpose inherit. For cheap searches define your own `haiku` searcher.
- A `/model` switch reaches every subagent that inherits; set `model` in the file to keep cheap roles cheap.
- A skill or agent whose `model` differs from the session's starts without cache hits, so each switch re-reads its context ([10](10-token-saving.md)).

**In agent pipelines** ([14](14-agent-organization.md)) the same idea, fixed per role:
| Model | Work assigned |
|---|---|
| haiku | Simple classification, summaries, voting, monitoring, translation |
| sonnet | For/against debate, intermediate judgment, web paperwork collection |
| opus | Coordination, allocation, veto |

Unattended coordination tries the top model first and, on a "usage credits required" error, reruns with a fallback model; no extra purchases ([run_headless.py](../../templates/agent-pipeline/scripts/run_headless.py)).

**Example** A searcher that stays cheap even when you switch the session to opus:
```markdown
---
name: searcher
description: Finds files and facts in the repository and returns a short summary with paths
model: haiku
effort: low
tools: Read, Grep, Glob
---
Search, read only what is needed, and answer in at most 10 lines with file paths and line numbers.
```
Check what actually ran: the `modelUsage` field in `claude -p --output-format json` lists the models used.

**Limits** Cheaper is not always better: in one small test, haiku came back empty in all 3 web-collection runs while sonnet found the items. Agent teams (experimental) use about 7× the tokens of a normal session when teammates run in plan mode (official costs page), so keep teams small. Whether this sizing rule improves results was not measured here; the [evals](../../evals) are where to test it. Model names and access depend on your plan and change over time.
