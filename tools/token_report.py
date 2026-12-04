#!/usr/bin/env python3
"""Shows daily token usage from local session logs. Read-only; calls no model."""
import collections, glob, json, os

days = collections.defaultdict(collections.Counter)
seen = set()
for f in glob.glob(os.path.expanduser("~/.claude/projects/**/*.jsonl"), recursive=True):
    for line in open(f, encoding="utf-8", errors="ignore"):
        try:
            d = json.loads(line)
            m = d["message"]
            u = m["usage"]
        except Exception:
            continue
        if d.get("type") != "assistant" or m.get("id") in seen:
            continue
        seen.add(m.get("id"))
        ctx = sum(u.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
        if not ctx:
            continue
        c = days[(d.get("timestamp") or "?")[:10]]
        c["calls"] += 1
        c["input"] += ctx
        c["write"] += u.get("cache_creation_input_tokens") or 0  # billed above the input price
        c["read"] += u.get("cache_read_input_tokens") or 0  # billed far below it
        c["output"] += u.get("output_tokens") or 0
        c["big"] += ctx > 200_000

print("date (UTC)   calls   avg input/call    input total    cache write     cache read  output total  calls >200k")
for day, c in sorted(days.items()):
    print(f"{day}  {c['calls']:>6}  {c['input'] // c['calls']:>14,}  {c['input']:>13,}  {c['write']:>13,}  {c['read']:>13,}  {c['output']:>12,}  {c['big']:>8}")
