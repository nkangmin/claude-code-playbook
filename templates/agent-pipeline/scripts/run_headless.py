"""Unattended call with restricted tools + model fallback. Usage: python3 scripts/run_headless.py "/round 1"  (check the options with claude --help first)"""
import json
import os
import shutil
import subprocess
import sys
import threading
from pathlib import Path

import usage_gate

ROOT = Path(__file__).resolve().parent.parent
MODEL, FALLBACK = "<top model>", "opus"
DENY = ["Edit(.env)", "Edit(.claude/**)", "Edit(scripts/**)"]


def command(prompt: str, model: str) -> list[str]:
    return [shutil.which("claude") or "claude", "-p", prompt, "--model", model, "--tools", "Read,Write,Bash,Agent",
            "--strict-mcp-config", "--allowedTools", "Edit(data/proposal.json)", "--disallowedTools", *DENY,
            "--max-turns", "40", "--permission-prompts", "none",
            "--output-format", "stream-json", "--verbose"]


def needs_credits(line: str) -> bool:
    try:
        j = json.loads(line)
        return ((j.get("rate_limit_info") or {}).get("errorCode") == "credits_required"
                or (j.get("type") == "result" and bool(j.get("is_error")) and "usage credits" in str(j.get("result"))))
    except (ValueError, AttributeError):
        return False


def run(prompt: str, model: str, timeout: float = 900) -> tuple[int, bool]:
    env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE", "ANTHROPIC"))}
    p = subprocess.Popen(command(prompt, model), cwd=str(ROOT), env=env, stdin=subprocess.DEVNULL,
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    timer = threading.Timer(timeout, p.kill)
    timer.start()
    denied = False
    try:
        for line in p.stdout:
            denied = denied or needs_credits(line)
            windows = usage_gate.parse_line(line)
            if windows:
                usage_gate.save(windows)
        return p.wait(), denied
    finally:
        timer.cancel()


def main(argv: list[str]) -> int:
    if usage_gate.blocked():
        return 10
    prompt = argv[0] if argv else "/round"
    code, denied = run(prompt, MODEL if not MODEL.startswith("<") else FALLBACK)
    if denied:  # fallback model instead of buying credits
        code, _ = run(prompt, FALLBACK)
    return code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
