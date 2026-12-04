#!/usr/bin/env python3
"""PreToolUse(Bash) hook: keep only the last 100 lines of a plain test command.

The full output is kept in a temp file whose path is printed when lines were cut,
so nothing is lost (idea from rtk: "nothing hidden").

Based on the example at https://code.claude.com/docs/en/costs. `pipefail` keeps
the test's exit code. Commands with pipes, redirects or chaining are left alone.
"""
import json
import os
import re
import sys

WRAPPER = ('set -o pipefail; f=$(mktemp); %s 2>&1 | tee "$f" | tail -n 100; s=$?; '
           '[ "$(wc -l < "$f")" -gt 100 ] && echo "[full output: $f]"; (exit $s)')
PATTERN = re.compile(r"(npm test|pytest|go test)( [^;&|<>`$#\\\x00-\x1f]*)?")


def main():
    if {"trim", "all"} & set(os.environ.get("PLAYBOOK_DISABLED_HOOKS", "").replace(",", " ").split()):
        return 0
    try:
        data = json.loads(sys.stdin.buffer.read())
        if data.get("tool_name", "Bash") != "Bash":
            return 0  # the rewrite below is bash syntax
        tool_input = data["tool_input"]
        command = tool_input["command"]
    except Exception:
        return 0
    if PATTERN.fullmatch(command):
        updated = dict(tool_input, command=WRAPPER % command)
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "updatedInput": updated}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
