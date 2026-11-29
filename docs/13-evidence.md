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

None of these sources tested this setup as a whole. It is a reasonable starting point, not a proven optimum: measure on your own work.
