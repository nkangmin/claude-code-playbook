#!/usr/bin/env python3
"""UserPromptSubmit hook: one line about context size as the session grows.

Everything in the main context is read again on every later turn, so a long session
pays for old tool output and long edits over and over. Above FIRST tokens, and again
at every STEP more, this adds one line before Claude reads the prompt: start a new
task in a fresh session (/handoff, then /clear), or keep bulky writes in a subagent.
The size comes from the last main-session reply's usage in the transcript.
"""
import json
import os
import sys


def _number(name, default):
    try:
        return max(1, int(os.environ.get(name, default)))
    except ValueError:
        return default


FIRST = _number("PLAYBOOK_CONTEXT_FIRST", 100000)
STEP = _number("PLAYBOOK_CONTEXT_STEP", 50000)
STATE_DIR = os.environ.get("PLAYBOOK_STATE_DIR") or os.path.join(os.path.expanduser("~"), ".claude", "playbook-state")


def context_tokens(lines):
    """Prompt size of the last main-session assistant reply, or 0."""
    size = 0
    for line in lines:
        if '"usage"' not in line:
            continue
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        usage = (entry.get("message") or {}).get("usage")
        if entry.get("isSidechain") or not isinstance(usage, dict):
            continue
        total = sum(usage.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
        if total:  # replies after an interrupt or API error report 0; keep the last real size
            size = total
    return size


def note(size, reported):
    """(text or None, new reported level). Speaks once per level: FIRST, FIRST+STEP, ..."""
    if size < FIRST:
        return None, 0  # after /clear or compaction the levels start over
    level = FIRST + (size - FIRST) // STEP * STEP
    if level <= reported:
        return None, reported
    return ("Context is about %dk tokens and every turn rereads it. If this prompt starts a different task, "
            "suggest /handoff and then /clear before starting. Otherwise give bulky writes (docs, many files) "
            "to a subagent and keep command output short." % (size // 1000)), level


def main():
    if {"context", "all"} & set(os.environ.get("PLAYBOOK_DISABLED_HOOKS", "").replace(",", " ").split()):
        return 0
    try:
        data = json.loads(sys.stdin.buffer.read())
        session = "".join(c for c in str(data.get("session_id") or "") if c.isalnum() or c == "-")
        if not session:
            return 0
        with open(data["transcript_path"], encoding="utf-8", errors="ignore") as f:
            f.seek(max(0, os.fstat(f.fileno()).st_size - 4_000_000))  # the tail is enough
            size = context_tokens(f)
        os.makedirs(STATE_DIR, mode=0o700, exist_ok=True)  # per user, not a shared /tmp
        state = os.path.join(STATE_DIR, "context-" + session)
        try:
            reported = int(open(state).read())
        except (OSError, ValueError):
            reported = 0
        text, level = note(size, reported)
        if level != reported:
            with open(state, "w") as f:
                f.write(str(level))
    except Exception:
        return 0
    if text:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": text}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
