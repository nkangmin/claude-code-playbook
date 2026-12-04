#!/usr/bin/env python3
"""Stop hook (opt-in): if this turn edited code files and ran no command after
the last edit, ask Claude once to verify or say why it did not (idea from the
gstack and taskmaster Stop gates).

It blocks at most once per turn (stop_hook_active). Edits to .md/.txt and other
notes do not count. Turn off with PLAYBOOK_DISABLED_HOOKS=stop.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from playbook_nudge import entries  # noqa: E402

EDITS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
RUNS = {"Bash", "PowerShell"}
NOTES = (".md", ".txt", ".rst", ".json", ".yaml", ".yml", ".toml", ".csv", ".lock")
REASON = ("Playbook: you edited code this turn and ran nothing after the last edit. "
          "Run a test or check and show the result, or say plainly what was not verified and why.")


def prompt(item):
    """True for a line the user typed (not a tool result or system text)."""
    if item.get("type") != "user" or item.get("isMeta"):
        return False
    content = (item.get("message") or {}).get("content")
    if isinstance(content, list):
        content = " ".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
    return isinstance(content, str) and bool(content.strip()) and not content.lstrip().startswith("<")


def unverified(items):
    """True if the last turn edited a code file and no command ran after that edit."""
    start = max((i for i, item in enumerate(items) if prompt(item)), default=0)
    edited = False
    for item in items[start:]:
        content = (item.get("message") or {}).get("content") if item.get("type") == "assistant" else None
        for block in content if isinstance(content, list) else []:
            if not isinstance(block, dict) or block.get("type") != "tool_use":
                continue
            path = str((block.get("input") or {}).get("file_path") or (block.get("input") or {}).get("notebook_path") or "")
            if block.get("name") in EDITS and path and not path.lower().endswith(NOTES):
                edited = True
            elif block.get("name") in RUNS:
                edited = False
    return edited


def main():
    if {"stop", "all"} & set(os.environ.get("PLAYBOOK_DISABLED_HOOKS", "").replace(",", " ").split()):
        return 0
    try:
        data = json.loads(sys.stdin.buffer.read())
        if data.get("stop_hook_active"):
            return 0
        block = unverified(entries(data["transcript_path"]))
    except Exception:
        return 0
    if block:
        print(json.dumps({"decision": "block", "reason": REASON}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
