"""코드가 판정하는 거부권. 종료코드 0=APPROVED, 1=VETO. 실행 스크립트에서도 validate() 를 다시 부른다."""
import json
import math
import sys

MAX_ACTIONS, MAX_AMOUNT = 3, 100  # <한도로 교체>


def validate(proposal) -> list[str]:
    actions = proposal.get("actions") if isinstance(proposal, dict) else None
    if not isinstance(actions, list):
        return ["actions 목록이 없습니다"]
    bad = [f"동작 수 {len(actions)} > {MAX_ACTIONS}"] if len(actions) > MAX_ACTIONS else []
    for a in actions:
        amount = a.get("amount") if isinstance(a, dict) else None
        if type(amount) not in (int, float) or not math.isfinite(amount) or not 0 <= amount <= MAX_AMOUNT:
            bad.append("amount 가 범위 밖입니다")
    return bad


def main(argv: list[str]) -> int:
    try:
        with open(argv[0], encoding="utf-8") as f:
            bad = validate(json.load(f))
    except (OSError, ValueError, IndexError) as e:
        bad = [f"읽기 실패 {type(e).__name__}"]  # 확인할 수 없으면 거부
    print(json.dumps({"verdict": "VETO" if bad else "APPROVED", "violations": bad}, ensure_ascii=False))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
