"""PreToolUse(Bash) hook: blocks dangerous commands. Receives the Claude Code hook JSON on stdin. exit 2 = block."""
import json
import re
import sys

BLOCK = [
    (r"\.env\b(?!\.example)", ".env access is forbidden"),
    (r"token_cache", "token cache access is forbidden"),
    (r"\brm\s+-(?=[a-zA-Z]*r)(?=[a-zA-Z]*f)[a-zA-Z]+", "rm -rf is forbidden"),
    (r"\bcurl\b|\bwget\b", "direct network calls are forbidden"),
    (r"approval\.json", "only a person may touch the approval file"),
]


def main() -> int:
    # fail-closed: block (exit 2) on any error. exit 1 is not treated as a block.
    try:
        cmd = (json.load(sys.stdin).get("tool_input") or {}).get("command", "")
        for pattern, message in BLOCK:
            if re.search(pattern, cmd):
                sys.stderr.write(f"BLOCKED: {message}\n")
                return 2
        return 0
    except Exception as e:
        sys.stderr.write(f"BLOCKED: hook error ({type(e).__name__})\n")
        return 2


if __name__ == "__main__":
    sys.exit(main())
