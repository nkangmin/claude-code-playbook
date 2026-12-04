#!/usr/bin/env python3
"""PreToolUse(Bash) hook: ask the user before commands that are hard to undo.

It only asks; it never approves anything. It is a guard against mistakes, not a
security boundary: a rewritten command can get past a pattern.
"""
import json
import os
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
    # shell reads of secrets (permissions.deny Read(...) does not cover Bash)
    (r"(?<![\w.])\.env(?![\w.-]*example)\b", "reading a secret file"),
    (r"(~|\$HOME|\$\{HOME\})/\.(ssh|aws)\b", "reading a secret file"),
    # PowerShell and cmd (matched without regard to case)
    (r"(?i)\b(Remove-Item|ri|rm|del|erase|rd|rmdir)\b[^;&|]*\s-r(e(c(u(r(se?)?)?)?)?)?\b", "recursive delete"),
    (r"(?i)\b(del|erase|rd|rmdir)\b[^;&|]*\s/s\b", "recursive delete"),
    (r"(?i)\b(irm|iwr|Invoke-RestMethod|Invoke-WebRequest)\b[^;&]*\|\s*(iex|Invoke-Expression)\b", "running a downloaded script"),
]


# Commands that run text as code. If one appears anywhere, quoted text and
# heredocs may be executed, so the whole command is checked as written.
EXECUTES_TEXT = re.compile(
    r"(?i)\b(bash|sh|zsh|eval|ssh|trap|xargs|source|pwsh|powershell|cmd|iex|Invoke-Expression)\b|\s-c\b")

# rm -r on a path inside these temp folders does not ask.
TEMP = re.compile(r"""^["']?(/tmp/|/private/tmp/|/var/folders/|\$TMPDIR/|\$\{TMPDIR\}/)[^*'"\s]""")


def strip_data(command):
    """Blank out text that is data, not commands: heredoc bodies, quoted strings, # comments."""
    lines, out, tag = command.split("\n"), [], None
    for line in lines:
        if tag is not None:
            if line.strip() == tag:
                tag = None
                out.append(line)
            continue  # heredoc body
        m = re.search(r"<<-?\s*(['\"]?)(\w+)\1", line)
        if m:
            tag = m.group(2)
        out.append(line)
    text = "\n".join(out)
    # a double-quoted string holding $( or ` runs code, and one holding $HOME
    # expands to a real path, so those are kept
    text = re.sub(r"'[^']*'", "''", text)
    text = re.sub(r'"(?:[^"\\$`]|\\.|\$(?!\(|\{?HOME\b))*"', '""', text)
    return re.sub(r"(^|\s)#[^\n]*", r"\1", text)


def temp_only(command):
    """True if every recursive rm in the command targets only temp-folder paths."""
    checked = 0
    for segment in re.split(r"[;&|\n]+", command):
        words = segment.split()
        if "rm" not in words or not re.search(ASK[0][0], segment):
            continue
        targets = [w for w in words[words.index("rm") + 1:] if not w.startswith("-")]
        if not targets or not all(TEMP.match(w) and ".." not in w for w in targets):
            return False
        checked += 1
    # every rm -r must be a plain one checked above (not one hidden in $(...) etc.)
    return checked > 0 and checked == len(re.findall(ASK[0][0], command))


def check(command):
    text = command if EXECUTES_TEXT.search(command) else strip_data(command)
    for pattern, reason in ASK:
        if re.search(pattern, text):
            if pattern == ASK[0][0] and temp_only(command):
                continue  # plain rm -r on temp folders only
            return reason
    return None


def main():
    if {"guard", "all"} & set(os.environ.get("PLAYBOOK_DISABLED_HOOKS", "").replace(",", " ").split()):
        return 0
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
