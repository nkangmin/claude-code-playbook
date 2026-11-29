"""Work log. Usage: python3 scripts/worklog.py "what" [--done|--fail]  |  --test. Never write secret values."""
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "data" / "worklog.txt"


def write(text: str, status: str = "WIP") -> None:
    LOG.parent.mkdir(exist_ok=True)
    rows = LOG.read_text(encoding="utf-8").splitlines() if LOG.exists() else []
    rows.append(f"{datetime.now():%Y-%m-%d %H:%M} [{status}] {' '.join(text.split())[:200]}")
    LOG.write_text("\n".join(rows[-60:]) + "\n", encoding="utf-8")


def main(argv: list[str]) -> int:
    if argv == ["--test"]:
        code = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=str(ROOT)).returncode
        write("tests", "FAIL" if code else "DONE")
        return code
    words = [a for a in argv if not a.startswith("--")]
    if not words:
        print(__doc__)
        return 2
    write(" ".join(words), "DONE" if "--done" in argv else "FAIL" if "--fail" in argv else "WIP")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
