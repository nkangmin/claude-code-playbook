#!/usr/bin/env python3
"""Status line: model, context use and 5-hour limit use. Calls no model (terminal CLI)."""
import json
import sys


def line(data):
    parts = [(data.get("model") or {}).get("display_name") or "Claude"]
    used = (data.get("context_window") or {}).get("used_percentage")
    if used is not None:
        parts.append("context %d%%" % used + (" - consider /compact or /clear" if used >= 70 else ""))
    limit = ((data.get("rate_limits") or {}).get("five_hour") or {}).get("used_percentage")
    if limit is not None:
        parts.append("5h limit %d%%" % limit)
    return " | ".join(parts)


if __name__ == "__main__":
    try:
        print(line(json.loads(sys.stdin.buffer.read())))
    except Exception:
        print("Claude")
