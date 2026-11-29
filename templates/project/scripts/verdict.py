"""A veto decided by code. Exit code 0=APPROVED, 1=VETO. The execution script calls validate() again too."""
import json
import math
import sys

MAX_ACTIONS, MAX_AMOUNT = 3, 100  # <replace with your limits>


def validate(proposal) -> list[str]:
    actions = proposal.get("actions") if isinstance(proposal, dict) else None
    if not isinstance(actions, list):
        return ["no actions list"]
    bad = [f"action count {len(actions)} > {MAX_ACTIONS}"] if len(actions) > MAX_ACTIONS else []
    for a in actions:
        amount = a.get("amount") if isinstance(a, dict) else None
        if type(amount) not in (int, float) or not math.isfinite(amount) or not 0 <= amount <= MAX_AMOUNT:
            bad.append("amount is out of range")
    return bad


def main(argv: list[str]) -> int:
    try:
        with open(argv[0], encoding="utf-8") as f:
            bad = validate(json.load(f))
    except (OSError, ValueError, IndexError) as e:
        bad = [f"read failed {type(e).__name__}"]  # veto if it cannot be verified
    print(json.dumps({"verdict": "VETO" if bad else "APPROVED", "violations": bad}, ensure_ascii=False))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
