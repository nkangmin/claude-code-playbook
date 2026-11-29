#!/usr/bin/env python3
"""PreToolUse(Bash) hook: keep only the last 100 lines of a plain test command.

Based on the example at https://code.claude.com/docs/en/costs. `pipefail` keeps
the test's exit code. Commands with pipes, redirects or chaining are left alone.
"""
import json
import re
import sys

PATTERN = re.compile(r"(npm test|pytest|go test)( [^;&|<>`$#\\\x00-\x1f]*)?")


def main():
    try:
        data = json.loads(sys.stdin.buffer.read())
        if data.get("tool_name", "Bash") != "Bash":
            return 0  # the rewrite below is bash syntax
        tool_input = data["tool_input"]
        command = tool_input["command"]
    except Exception:
        return 0
    if PATTERN.fullmatch(command):
        updated = dict(tool_input, command="set -o pipefail; %s 2>&1 | tail -n 100" % command)
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "updatedInput": updated}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
