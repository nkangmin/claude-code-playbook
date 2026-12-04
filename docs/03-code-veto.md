# 03. A veto decided by code

**What** Deterministic code decides whether limits and prohibitions are satisfied, and agents cannot overturn the result.

**Why** An LLM can be talked into things or get arithmetic wrong.

**How**
1. The proposing agent writes `data/proposal.json`.
2. The veto agent runs the check script and reports the result as is ([verdict.py](../templates/project/scripts/verdict.py)).
3. On VETO, revise once. On a second VETO, stop.
4. **The execution script checks again by itself**, so it is blocked even if an agent skips the check.
5. Irreversible actions need two switches (a config value + an approval given directly by a person), and the approval expires over time. An agent cannot approve (arm); it can only disarm.

6. When the judgement cannot be code, a separate checker with a clean context (no proposer conversation, only the output and the criteria) is the next best thing. Anthropic found tuning a separate evaluator to be skeptical far easier than making a generator critical of its own work.

**Limits** Only rules you can write as code are enforced. Permissions must also stop agents from editing the rule code ([05](05-hook-guard.md)). Protect the check code with tests.
