# Evals

Six small Python tasks for comparing Claude Code setups (rules on or off, a hook on or off, another model).

| Task | Kind |
|---|---|
| `fix-slugify` | Bug fix: hyphens, punctuation, non-English letters |
| `fix-pagination` | Bug fix: 1-based pages, partial last page, bad input |
| `feature-expense-report` | Feature: a `--by category` option with exact output |
| `feature-retry` | Feature: a retry decorator with backoff, injected sleep |
| `hard-expression-eval` | Hard: an arithmetic parser with precedence, `**`, unary minus, no `eval` |
| `hard-lru-ttl` | Hard: an LRU cache with exact TTL, expired entries evicted first |

Each task has `project/` (what Claude gets), `hidden_test.py` (copied in only after Claude finishes) and `solution/` (a reference answer). `tests/test_evals.py` checks that every starting project fails its hidden test and every solution passes.

```bash
python3 tools/eval_run.py evals/tasks.jsonl
```
```bash
python3 tools/eval_run.py evals/tasks.jsonl --run -k 3 --keep /tmp/failed-trials
```
The first only counts runs. The second runs `claude -p` 18 times in temporary copies (it uses your Claude usage) and reports pass@k and pass^k ([13](../docs/en/13-install.md)).
