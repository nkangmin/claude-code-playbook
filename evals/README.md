# Evals

Nine small Python tasks for comparing Claude Code setups (rules on or off, a hook on or off, another model).

| Task | Kind |
|---|---|
| `fix-slugify` | Bug fix: hyphens, punctuation, non-English letters |
| `fix-pagination` | Bug fix: 1-based pages, partial last page, bad input |
| `feature-expense-report` | Feature: a `--by category` option with exact output |
| `feature-retry` | Feature: a retry decorator with backoff, injected sleep |
| `hard-expression-eval` | Hard: an arithmetic parser with precedence, `**`, unary minus, no `eval` |
| `hard-lru-ttl` | Hard: an LRU cache with exact TTL, expired entries evicted first |
| `hard-semver` | Hard: npm-style ranges, `^0.x`, pre-release rules, precedence |
| `hard-money` | Hard: exact `Decimal` amounts, accounting negatives, strict thousands groups, line numbers in errors |
| `hard-inventory` | Hard: all-or-nothing reservation; the hidden test also re-runs the original tests, so editing them does not help |

Each task has `project/` (what Claude gets), `hidden_test.py` (copied in only after Claude finishes) and `solution/` (a reference answer). `tests/test_evals.py` checks that every starting project fails its hidden test and every solution passes.

```bash
python3 tools/eval_run.py evals/tasks.jsonl
```
```bash
python3 tools/eval_run.py evals/tasks.jsonl --run -k 3 --keep /tmp/failed-trials
```
The first only counts runs. The second runs `claude -p` 27 times in temporary copies (it uses your Claude usage) and reports pass@k and pass^k ([13](../docs/en/13-install.md)).

**Kit on or off** Add `--vanilla` to run the same trials without anything from `~/.claude` (rules, hooks, deny rules, plugins): it passes `--setting-sources project,local`. A quick check confirmed the difference: with user settings the guard refused `cat .env` and the user rule was in context; with `--vanilla` neither was. `--out` records `"setup": "user"` or `"vanilla"` on each line.
```bash
python3 tools/eval_run.py evals/tasks.jsonl --run -k 3 --model sonnet --out trials.jsonl
```
```bash
python3 tools/eval_run.py evals/tasks.jsonl --run -k 3 --model sonnet --vanilla --out trials.jsonl
```
**Ceiling** On 2026-12-05 haiku, sonnet and opus passed all of the first six tasks, and a one-trial haiku pilot passed the three newest as well. Pass rate alone no longer separates models or setups here, so compare tokens, cost and turns, and add tasks from your own real failures ([13](../docs/en/13-install.md)).

