"""Daily publish for this repository: commit, scan the whole history, push.

  python3 tools/release.py "what changed"

Uses the scanner in templates/agent-pipeline/scripts/publish.py. Nothing is pushed if the scan hits.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "templates" / "agent-pipeline" / "scripts"))
import publish as scanner  # noqa: E402

scanner.ROOT = ROOT


def main(argv: list[str]) -> int:
    if len(argv) != 1 or not argv[0].strip() or argv[0].startswith("-"):
        print(__doc__)
        return 2
    email = subprocess.run(["git", "-C", str(ROOT), "config", "user.email"], capture_output=True, text=True).stdout.strip()
    if not email.endswith("@users.noreply.github.com"):
        print("This is a public repository, so commit with your GitHub noreply address (GitHub > Settings > Emails):\n"
              f'  git -C "{ROOT}" config user.email "<ID+username@users.noreply.github.com>"')
        return 1
    scanner.git("add", "-A")
    if scanner.git("status", "--porcelain").strip():
        scanner.git("commit", "-m", argv[0])
    else:
        print("No new changes. Pushing any unpushed commits.")
    bad = scanner.scan_history()
    if bad:
        print("Possible sensitive data, nothing was pushed:")
        for path, rule in bad:
            print(f"- {path}: {rule}")
        print("The commit is still local. Remove it from history before publishing (last commit: git reset --soft HEAD~1).")
        return 1
    print("Sensitive data scan passed")
    return subprocess.run(["git", "-C", str(ROOT), "push", "origin", "HEAD"]).returncode


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
