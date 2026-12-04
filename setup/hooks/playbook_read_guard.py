#!/usr/bin/env python3
"""PreToolUse(Read) hook: stop whole-file reads of large text files.

A large file read without offset or limit enters the context in full and is reread
on every later turn. This sends Claude back to search first and read a range. Passing
limit (or offset) reads anything on purpose, so nothing is blocked for good.
"""
import json
import os
import sys

LIMIT = 20000  # bytes; about 5,000 tokens
SKIP = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".ipynb", ".svg"}


def reason(tool_input):
    """Why this read should be narrowed, or None to let it through."""
    path = tool_input.get("file_path") or ""
    if any(tool_input.get(k) is not None for k in ("offset", "limit", "pages")):
        return None
    if os.path.splitext(path)[1].lower() in SKIP:
        return None
    if not os.path.isfile(path):
        return None  # missing, a folder or a device: let Read handle it
    try:
        size = os.path.getsize(path)
    except OSError:
        return None  # missing or unreadable: let Read report it
    if size <= LIMIT:
        return None
    lines, seen = 0, 0
    with open(path, "rb") as f:
        while seen < 8_000_000:  # enough to describe it; never scan a huge file whole
            chunk = f.read(1 << 20)
            if not chunk:
                break
            lines, seen = lines + chunk.count(b"\n"), seen + len(chunk)
    count = "%d lines" % lines if seen >= size else "over %d lines" % lines
    return ("Playbook read guard: %s is %d KB (%s). Grep it for what you need, then Read with "
            "offset and limit. To read it whole on purpose, pass limit." % (path, size // 1000, count))


def main():
    if {"read", "all"} & set(os.environ.get("PLAYBOOK_DISABLED_HOOKS", "").replace(",", " ").split()):
        return 0
    try:
        why = reason(json.loads(sys.stdin.buffer.read())["tool_input"])
    except Exception:
        return 0
    if why:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": why}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
