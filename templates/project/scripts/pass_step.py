"""단계 결과 JSON 을 검사해 저장한다. 사용: python3 scripts/pass_step.py <에이전트> < 결과.json"""
import json
import sys
from pathlib import Path

STEPS = Path(__file__).resolve().parent.parent / "data" / "steps"
AGENTS = {"analyst", "proposer", "reviewer"}


def main(argv: list[str]) -> int:
    text = sys.stdin.read()
    if len(argv) != 1 or argv[0] not in AGENTS or len(text) > 6000:
        print("거절: 에이전트 이름 또는 크기")
        return 1
    try:
        value = json.loads(text)
    except ValueError:
        print("거절: JSON 이 아닙니다")
        return 1
    STEPS.mkdir(parents=True, exist_ok=True)
    (STEPS / f"{argv[0]}.json").write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
