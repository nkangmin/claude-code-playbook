#!/usr/bin/env python3
"""PreToolUse(Bash) hook: ask the user before commands that are hard to undo.

It only asks; it never approves anything. It is a guard against mistakes, not a
security boundary: a rewritten command can get past a pattern.
"""
import json
import re
import sys

ASK = [
    (r"\brm\s+(-[a-zA-Z]*[rR][a-zA-Z]*|--recursive)\b", "recursive delete"),
    (r"\bgit\s+push\b[^;&|]*\s(--force(-with-lease)?|-f)\b", "force push"),
    (r"\bgit\s+reset\b[^;&|]*--hard\b", "git reset --hard"),
    (r"\bgit\s+clean\b[^;&|]*\s-[a-zA-Z]*f", "git clean -f"),
    (r"\bfind\b[^;&|]*\s-delete\b", "find -delete"),
    (r"\bfind\b[^;&|]*\s-exec(dir)?\s+rm\b", "find -exec rm"),
    (r"\bgit\s+checkout\b[^;&|]*\s(--|\.)(\s|$)", "discarding uncommitted changes"),
    (r"\bgit\s+restore\b(?![^;&|]*--staged)", "discarding uncommitted changes"),
    (r"\b(curl|wget)\b[^;&]*\|\s*(sudo\s+)?(ba|z)?sh\b", "running a downloaded script"),
    (r"\bsudo\s", "sudo"),
    # PowerShell and cmd (matched without regard to case)
    (r"(?i)\b(Remove-Item|ri|rm|del|erase|rd|rmdir)\b[^;&|]*\s-r(e(c(u(r(se?)?)?)?)?)?\b", "recursive delete"),
    (r"(?i)\b(del|erase|rd|rmdir)\b[^;&|]*\s/s\b", "recursive delete"),
    (r"(?i)\b(irm|iwr|Invoke-RestMethod|Invoke-WebRequest)\b[^;&]*\|\s*(iex|Invoke-Expression)\b", "running a downloaded script"),
]


def check(command):
    for pattern, reason in ASK:
        if re.search(pattern, command):
            return reason
    return None


def main():
    try:
        command = json.loads(sys.stdin.buffer.read())["tool_input"]["command"]
        reason = check(command)
    except Exception:
        return 0  # unreadable input: leave the normal permission flow in charge
    if reason:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": "Playbook guard: " + reason}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
