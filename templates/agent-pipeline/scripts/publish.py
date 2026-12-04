"""Scan for sensitive data, then commit and push to GitHub.

  python scripts/publish.py --check          scan only (full commit history of the current branch)
  python scripts/publish.py "what changed"    test → commit → scan → push

Nothing is pushed if the scan hits. Matched values are never printed, only file names and rules.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

BAD_PATHS = re.compile(r"(^|/)(\.env(?!\.example$)[^/]*|[^/]*token_cache[^/]*|[^/]*\.(pem|key|p12))$|^(data|logs)/")
RULES = {
    "bot token": r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b",
    "API key": r"\b(sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{30,}|AIza[\w-]{35}|AKIA[0-9A-Z]{16})",
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "JWT": r"\beyJ[\w-]{10,}\.eyJ[\w-]{10,}\.[\w-]{10,}",
    "filled-in secret entry": r"(?m)^[ \t]*(export )?[A-Z_]*(SECRET|TOKEN|API_KEY|APP_KEY|PASSWORD|CHAT_ID|ACCOUNT)[A-Z_]*=[\"']?[A-Za-z0-9_\-:/+]{8,}",
    "personal email": r"[\w.+-]+@(gmail|naver|daum|kakao|icloud|hanmail|outlook|hotmail)\.(com|net)",
    "Tailscale address": r"\b[\w-]+\.(?!tail1(234)?\.)[\w-]+\.ts\.net\b",
    "local machine path": r"/(Users|home)/" r"(?!(?:you|me)\b)[A-Za-z][\w.-]*",  # you, me: placeholder names in docs and tests
}
COMPILED = {name: re.compile(rx) for name, rx in RULES.items()}
SKIP_CONTENT = ("vendor/",)


def git(*args: str) -> bytes:
    return subprocess.run(["git", "-C", str(ROOT), "-c", "core.quotepath=false", *args], check=True, capture_output=True).stdout


def findings(path: str, text: str) -> list[tuple[str, str]]:
    out = [(path, "file that must not be published")] if BAD_PATHS.search(path) else []
    if not path.startswith(SKIP_CONTENT):
        out += [(path, name) for name, rx in COMPILED.items() if rx.search(text)]
    return out


def scan_history() -> list[tuple[str, str]]:
    """Looks at every commit and file version on the branch, because deleted files still in history get pushed too."""
    found: set[tuple[str, str]] = set()
    wanted: list[tuple[str, str]] = []
    for line in git("rev-list", "--objects", "HEAD").decode().splitlines():
        sha, _, path = line.partition(" ")
        if not path:
            continue
        if path.startswith(SKIP_CONTENT):
            found.update(findings(path, ""))          # vendored files: check the file name only
        else:
            wanted.append((sha, path))
    out = subprocess.run(["git", "-C", str(ROOT), "cat-file", "--batch"], input="".join(f"{s}\n" for s, _ in wanted).encode(),
                         check=True, capture_output=True).stdout
    at = 0
    for _, path in wanted:
        end = out.index(b"\n", at)
        _, kind, size = out[at:end].split()
        body = out[end + 1:end + 1 + int(size)]
        at = end + 2 + int(size)
        if kind == b"blob":
            found.update(findings(path, body.decode("utf-8", "ignore")))
    authors = git("log", "--format=%ae %ce %B", "HEAD").decode()
    if COMPILED["personal email"].search(authors):
        found.add(("commit author/message", "personal email"))
    return sorted(found)


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    if argv[0] != "--check":
        if subprocess.run([sys.executable, str(ROOT / "scripts" / "worklog.py"), "--test"]).returncode:
            print("Tests failed: nothing was pushed.")
            return 1
        git("add", "-A")
        if git("status", "--porcelain").strip():
            git("commit", "-m", argv[0])
    bad = scan_history()
    if bad:
        print("Possible sensitive data, nothing was pushed:")
        for path, rule in bad:
            print(f"- {path}: {rule}")
        return 1
    print("Sensitive data scan passed")
    if argv[0] == "--check":
        return 0
    if not git("remote").strip():
        print("No remote repository yet. Committed only.")
        return 1
    return subprocess.run(["git", "-C", str(ROOT), "push", "-u", "origin", "HEAD"]).returncode


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
