"""Code filters first. With no candidates, no agent is called. data/items.json: [{"id": "ITEM1", "score": 0.9}]"""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def candidates(items: list[dict]) -> list[dict]:
    return [i for i in items if i.get("score", 0) >= 0.8][:5]  # <replace with your selection criteria>


def agents(found: list[dict]) -> list[list[str]]:
    """Outer list is order, inner list is concurrent calls."""
    return [["analyst"], ["proposer"], ["reviewer"]] if found else []


def main() -> int:
    source = DATA / "items.json"
    found = candidates(json.loads(source.read_text(encoding="utf-8")) if source.exists() else [])
    steps = " → ".join(f"({', '.join(g)})" for g in agents(found)) or "none"
    DATA.mkdir(exist_ok=True)
    (DATA / "engine_plan.md").write_text(
        f"Agents to call (in order, parentheses run concurrently): {steps}\nDo not call agents that are not listed here.\n"
        f"Candidates: {json.dumps(found, ensure_ascii=False)}\n", encoding="utf-8")
    print(steps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
