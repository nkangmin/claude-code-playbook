"""작업 기록. 사용: python3 scripts/worklog.py "내용" [--done|--fail]  |  --test. 비밀 값은 적지 않는다."""
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "data" / "worklog.txt"


def write(text: str, status: str = "진행") -> None:
    LOG.parent.mkdir(exist_ok=True)
    rows = LOG.read_text(encoding="utf-8").splitlines() if LOG.exists() else []
    rows.append(f"{datetime.now():%Y-%m-%d %H:%M} [{status}] {' '.join(text.split())[:200]}")
    LOG.write_text("\n".join(rows[-60:]) + "\n", encoding="utf-8")


def main(argv: list[str]) -> int:
    if argv == ["--test"]:
        code = subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=str(ROOT)).returncode
        write("테스트", "실패" if code else "완료")
        return code
    words = [a for a in argv if not a.startswith("--")]
    if not words:
        print(__doc__)
        return 2
    write(" ".join(words), "완료" if "--done" in argv else "실패" if "--fail" in argv else "진행")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
