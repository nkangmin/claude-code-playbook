# 13. What the setup is based on

Read in November 2026. "Abstract only" means numbers and limits come from the abstract; the paper body was not read. Long documentation pages were read partly in full and partly through summaries.

## Research
| Source | Read | Finding | Used for | Limit |
|---|---|---|---|---|
| [Evaluating AGENTS.md](https://arxiv.org/abs/2602.11988) | Abstract only | Context files did not generally improve task success and raised inference cost by over 20% on average; useful for non-standard practices | Keep rules few; no repository overviews | Measured repository files, not user-wide rules |
| [How Many Instructions Can LLMs Follow at Once?](https://arxiv.org/abs/2507.11538) | Abstract only | Best models reached 68% accuracy at 500 instructions; bias toward earlier ones | Few rules, important ones first | Keyword task, not coding |
| [Lost in the Middle](https://arxiv.org/abs/2307.03172) | Abstract only | Information in the middle of long input is used worse | Smaller working context | QA tasks, older models |
| [The Complexity Trap](https://arxiv.org/abs/2508.21433) | Abstract only | Masking old tool output halved cost and matched LLM summarization | Compact instructions drop raw output | Claude Code has no setting used here that does masking itself |
| [Context Rot](https://www.trychroma.com/research/context-rot) | Most of the report | Accuracy degrades as input grows, in all 18 models tested | Earlier compaction, `/clear` | Synthetic or narrow tasks; vendor report |

## Anthropic documentation and posts
| Source | Used for |
|---|---|
| [Best practices](https://code.claude.com/docs/en/best-practices) | Verify with evidence; put enforcement in hooks, not prose |
| [Memory](https://code.claude.com/docs/en/memory) | Short `CLAUDE.md` |
| [Hooks](https://code.claude.com/docs/en/hooks) | Hook input and output format |
| [Permissions](https://code.claude.com/docs/en/permissions) | Deny rule syntax and its gaps |
| [Status line](https://code.claude.com/docs/en/statusline) | Context and limit fields |
| [Costs](https://code.claude.com/docs/en/costs) | Test output filter, habits |
| [Sandboxing](https://code.claude.com/docs/en/sandboxing) | Why it is mentioned but not enabled |
| [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | Minimal, high-signal context (an essay, not an experiment) |

## Community repositories
READMEs of Claude Code and agent repositories with many stars, downloads or recommendations, read in December 2026. Their numbers are their own.

| Source | Idea | Used for |
|---|---|---|
| [andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) | Simplicity first, surgical changes | One `CLAUDE.md` line: smallest change, leave unrelated code alone |
| [ponytail](https://github.com/DietrichGebert/ponytail) | Check the codebase and standard library before writing new code | Same line ("reuse what exists") |
| [rtk](https://github.com/rtk-ai/rtk) | Cut output, but say where the full version is | Test trim hook keeps the full log in a temp file |
| [gstack](https://github.com/garrytan/gstack) | Destructive-command guard (98.1% caught in its replay); hooks enforce what models skip | Supports the existing guard; no change |
| [caveman](https://github.com/JuliusBrussee/caveman) | Terser answers; "be concise" is already the baseline | Not installed ([06](06-token-saving.md)) |
| [claude-code-best-practice](https://github.com/shanraisshan/claude-code-best-practice) | Focused `/compact`, `/rewind` over correcting, subagents for context | Habits in [06](06-token-saving.md) |

| [ECC](https://github.com/affaan-m/ECC) | Guard covers path `git checkout` and `find -exec` | Guard asks before `checkout -- .`, `restore`, `find -exec rm` |
| [ponytail](https://github.com/DietrichGebert/ponytail) | "98% of risky logic ships with a test" vs 68% without | One `CLAUDE.md` line on small tests for risky logic |
| [gstack](https://github.com/garrytan/gstack) | Replays real commands to count false alarms (0.39% asked on harmless) | [guard_replay.py](../global/guard_replay.py) |
| [caveman](https://github.com/JuliusBrussee/caveman), [ccusage](https://github.com/ryoppippi/ccusage) | Cost tracks cache writes, not only tokens | Cache write/read columns in `token_report.py` |
| [task-master](https://github.com/eyaltoledano/claude-task-master) | MCP tool definitions cost tokens | Habit in [06](06-token-saving.md) |
| [superpowers](https://github.com/obra/superpowers), [learn-claude-code](https://github.com/shareAI-lab/learn-claude-code), [security-audit-skill](https://github.com/cloudflare/security-audit-skill), [autoresearch](https://github.com/karpathy/autoresearch) | Re-inject rules after compaction; Stop gates; a separate refuter; keep-or-discard loops | Not applied: unmeasured, or more rules and hooks than they would save |

Also read, not applied: opencode, Codex, Gemini CLI, Cline, OpenHands, deer-flow, oh-my-openagent, pi, ruflo, Playwright MCP, claude-code-action, Agent SDK, agency-agents, gsd, addyosmani/agent-skills, anthropics/skills, awesome-claude-code. They are other harnesses, need extra runtimes or services, or repeat what is already here.

**How to read a saving claim** Block the tool in the comparison arm (codegraph found 26 of 28 control runs used it anyway), keep an untouched holdout (headroom keeps 10%), and give n.

None of these sources tested this setup as a whole. It is a reasonable starting point, not a proven optimum: measure on your own work.
