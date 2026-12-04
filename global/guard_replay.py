#!/usr/bin/env python3
"""Replays past Bash commands from local session logs through the playbook guard.

Shows how often the guard would have asked, and for which commands, so its
false alarms can be measured (idea from gstack's guard replay). Read-only.
"""
import collections, glob, json, os, re, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "hooks"))
from playbook_guard import ASK

commands, asked = set(), collections.Counter()
for f in glob.glob(os.path.expanduser("~/.claude/projects/**/*.jsonl"), recursive=True):
    for line in open(f, encoding="utf-8", errors="ignore"):
        if '"Bash"' not in line:
            continue
        try:
            content = json.loads(line)["message"]["content"]
        except Exception:
            continue
        for block in content if isinstance(content, list) else []:
            if isinstance(block, dict) and block.get("type") == "tool_use" and block.get("name") == "Bash":
                command = (block.get("input") or {}).get("command")
                if isinstance(command, str) and command not in commands:
                    commands.add(command)
                    for pattern, reason in ASK:
                        m = re.search(pattern, command)
                        if m:  # show the matched text with a little context
                            snippet = command[max(m.start() - 20, 0):m.end() + 20].replace("\n", " ")
                            asked[(reason, snippet)] += 1
                            break

total = sum(asked.values())
print(f"distinct Bash commands: {len(commands):,}  guard would ask: {total:,} "
      f"({100 * total / max(len(commands), 1):.2f}%)")
by_reason = collections.Counter(reason for reason, _ in asked.elements())
for reason, n in by_reason.most_common():
    print(f"  {n:>5}  {reason}")
print("examples (check whether each was really risky):")
for (reason, command), _ in list(asked.items())[:int(sys.argv[1]) if len(sys.argv) > 1 else 15]:
    print(f"  [{reason}] {command}")
