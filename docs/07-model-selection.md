# 07. Model selection and fallback

**How** Split by task difficulty and the cost of a mistake.

| Model | Work assigned |
|---|---|
| haiku | Simple classification, summaries, voting, monitoring, translation |
| sonnet | For/against debate, intermediate judgment, web paperwork collection |
| opus | Coordination, allocation, veto |

- Set it with `model` in the agent frontmatter.
- Unattended coordination tries the top model first and, on a "usage credits required" error, reruns with a fallback model. No extra purchases ([run_headless.py](../templates/project/scripts/run_headless.py)).
- Cheaper is not always better. In a web paperwork collection test, haiku came back empty in all 3 runs while sonnet found the items (one small test).

- `effort` can also be set per agent. `CLAUDE_CODE_SUBAGENT_MODEL` sets the default for agents without a model; with `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` it overrides theirs too (v2.1.257+).
- A skill or agent whose `model` differs from the session's starts without cache hits, so switching costs a full re-read.

**Example** Frontmatter for a cheap, narrow role:
```markdown
---
name: news-summary
description: Summarizes collected headlines into 5 lines
model: haiku
tools: Read
---
```
Check what actually ran: the `modelUsage` field in `claude -p --output-format json` lists the models used.

**Limits** Model names, pricing and access depend on the account and the time. Environment variables or call arguments can override the frontmatter, so verify which model is actually used.
