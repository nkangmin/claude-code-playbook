#!/usr/bin/env python3
"""Where tool output goes in past sessions, and what the read guard and web-reader would cut.

Reads main-session logs in ~/.claude/projects (read-only; subagent logs are left out,
since their output never reached the main context). For each tool: share of all tool-result
characters. Then two estimates:
- read guard: Read results without offset/limit over 20,000 characters would have been
  replaced by a search plus a range (counted as 2,000 characters each);
- web-reader: WebFetch/WebSearch results in the main session would have come back as an
  answer of at most 10 lines (counted as 1,500 characters each).
Characters, not tokens, and an estimate: the hook measures file bytes while this counts
result characters (line-number prefixes add some, multi-byte text counts less), and a
blocked read can cost an extra turn.
"""
import collections
import glob
import json
import os
import sys

READ_LIMIT, AFTER_READ, AFTER_WEB = 20000, 2000, 1500
SKIP = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".ipynb", ".svg"}  # as in the read guard


def text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(x.get("text", "") for x in content if isinstance(x, dict))
    return ""


def results(lines):
    """(tool name, tool input, result text) for each tool result in one session log."""
    uses = {}
    for line in lines:
        try:
            content = (json.loads(line).get("message") or {}).get("content")
        except Exception:
            continue
        for block in content if isinstance(content, list) else []:
            if not isinstance(block, dict):
                continue
            if block.get("type") == "tool_use":
                uses[block.get("id")] = (block.get("name", "?"), block.get("input") or {})
            elif block.get("type") == "tool_result":
                name, tool_input = uses.get(block.get("tool_use_id"), ("?", {}))
                yield name, tool_input, text_of(block.get("content"))


def estimate(items):
    """-> (chars per tool, total chars, chars the read guard would cut, chars web-reader would cut)."""
    per, read_cut, web_cut = collections.Counter(), 0, 0
    for name, tool_input, text in items:
        per["mcp" if name.startswith("mcp__") else name] += len(text)
        if (name == "Read" and len(text) > READ_LIMIT and os.path.splitext(tool_input.get("file_path") or "")[1].lower() not in SKIP
                and all(tool_input.get(k) is None for k in ("offset", "limit", "pages"))):
            read_cut += len(text) - AFTER_READ
        if name in ("WebFetch", "WebSearch") and len(text) > AFTER_WEB:
            web_cut += len(text) - AFTER_WEB
    return per, sum(per.values()), read_cut, web_cut


def main():
    items = []
    for path in glob.glob(os.path.expanduser("~/.claude/projects/**/*.jsonl"), recursive=True):
        if "subagents" in path.split(os.sep):
            continue
        with open(path, encoding="utf-8", errors="ignore") as f:
            items += list(results(f))
    per, total, read_cut, web_cut = estimate(items)
    if not total:
        print("no tool results found")
        return 0
    print("tool results: %d, %d characters" % (len(items), total))
    for name, size in per.most_common(6):
        print("  %-10s %5.1f%%" % (name, 100 * size / total))
    print("read guard would cut about %.1f%%, web-reader about %.1f%% (of tool-result characters)" % (
        100 * read_cut / total, 100 * web_cut / total))
    return 0


if __name__ == "__main__":
    sys.exit(main())
