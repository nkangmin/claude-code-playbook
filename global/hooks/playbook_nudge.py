#!/usr/bin/env python3
"""PostToolUseFailure(Bash) hook: after 3 failed Bash calls in a row, tell Claude
to stop retrying and change approach (idea from token-optimizer).

The streak is counted from the session log, so no state file and no hook on
successful calls are needed. Silent otherwise. Turn off with
PLAYBOOK_DISABLED_HOOKS=nudge.
"""
import json
import os
import sys

LIMIT = 3
TEXT = ("Playbook: %d Bash calls in a row have failed. Stop retrying variations. "
        "Read the error, find the cause, and change approach, or ask the user.")


def entries(path, size=400_000):
    """Parsed lines from the end of a session log (the first may be cut, so it is skipped if broken)."""
    try:
        with open(path, "rb") as f:
            f.seek(max(0, os.path.getsize(path) - size))
            lines = f.read().decode("utf-8", "ignore").splitlines()
    except OSError:
        return []
    out = []
    for line in lines:
        try:
            out.append(json.loads(line))
        except ValueError:
            pass
    return out


def blocks(items, role):
    for item in items:
        if item.get("type") == role and isinstance((item.get("message") or {}).get("content"), list):
            for block in item["message"]["content"]:
                if isinstance(block, dict):
                    yield block


def streak(items, current=None):
    """Failed Bash results in a row at the end of the log, plus the current failure."""
    bash = {b.get("id") for b in blocks(items, "assistant") if b.get("type") == "tool_use" and b.get("name") == "Bash"}
    results = [b for b in blocks(items, "user") if b.get("type") == "tool_result" and b.get("tool_use_id") in bash
               and b.get("tool_use_id") != current]
    count = 1
    for result in reversed(results):
        if result.get("is_error") is not True or "doesn't want to proceed" in str(result.get("content")):
            break
        count += 1
    return count


def main():
    if {"nudge", "all"} & set(os.environ.get("PLAYBOOK_DISABLED_HOOKS", "").replace(",", " ").split()):
        return 0
    try:
        data = json.loads(sys.stdin.buffer.read())
        if data.get("is_interrupt") or data.get("tool_name", "Bash") != "Bash":
            return 0
        count = streak(entries(data["transcript_path"]), data.get("tool_use_id"))
    except Exception:
        return 0
    if count >= LIMIT and count % LIMIT == 0:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PostToolUseFailure",
                                                 "additionalContext": TEXT % count}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
