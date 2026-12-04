# 04. Filter with code first, call only the agents you need

**What** Python does collection, metric calculation and candidate selection, then code writes a file listing the agents to call this time.

**Why** When there is nothing to look at, there are zero model calls.

**How** ([engine_filter.py](../templates/project/scripts/engine_filter.py))
- `candidates()` → `agents(candidates)` → a list of groups to call concurrently. If empty, call nothing.
- `data/engine_plan.md` says: "in order, parentheses run concurrently, **do not call agents that are not listed here**".
- Computed values are attached to each candidate line so agents do not recompute them.
- If the data is stale, no candidates are produced.
- Afterwards, code rejects any proposal outside the engine's candidates.
- Engine, risk profile and agent lineup are kept in a table per type of work (mode).

- Scripts print only the answer (a count, a path, a verdict), not raw data, so less enters the context.

**Limits** Agents never get a chance to see what the filter missed. Review the filter criteria periodically.
