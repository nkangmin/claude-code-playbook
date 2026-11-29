# 05. Hook guards and permissions

**What** A `PreToolUse` hook inspects Bash commands before they run, and `permissions.allow/deny` forms a second layer.

**Why** Unlike a "don't do that" instruction, a hook actually blocks.

**How** ([guard_hook.py](../templates/project/scripts/guard_hook.py), [settings.json](../templates/project/.claude/settings.json))
- Read `tool_input.command` from the JSON on stdin. **Exit 2 = block** (exit 1 does not block).
- Block on any error (fail-closed). Append `|| exit 2` for the case where the script itself fails to start.
- Examples blocked: secret files, token caches, `rm -rf`, `curl`/`wget`, approval files.
- Keep allow rules narrow, per script, such as `Bash(python scripts/x.py*)`. The command file must also say "Bash is only for a single `python scripts/...` line" so it matches the allow list.

**Test**
```bash
echo '{"tool_input":{"command":"cat .env"}}' | python3 scripts/guard_hook.py; echo $?
```
It should print `2`.

**Limits** Only `Bash` is inspected, and a regex can be bypassed with a rewritten command. Treat it as a guard against mistakes, not a security boundary, and combine it with file permissions, sandboxing and deny rules. The template's `.env` rule is broad and may give false positives.
