"""코드가 먼저 거른다. 후보가 없으면 에이전트를 부르지 않는다. data/items.json: [{"id": "ITEM1", "score": 0.9}]"""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def candidates(items: list[dict]) -> list[dict]:
    return [i for i in items if i.get("score", 0) >= 0.8][:5]  # <선별 기준으로 교체>


def agents(found: list[dict]) -> list[list[str]]:
    """바깥 목록은 순서, 안쪽 목록은 동시 호출."""
    return [["analyst"], ["proposer"], ["reviewer"]] if found else []


def main() -> int:
    source = DATA / "items.json"
    found = candidates(json.loads(source.read_text(encoding="utf-8")) if source.exists() else [])
    steps = " → ".join(f"({', '.join(g)})" for g in agents(found)) or "없음"
    DATA.mkdir(exist_ok=True)
    (DATA / "engine_plan.md").write_text(
        f"부를 에이전트(순서대로, 괄호 안은 동시에): {steps}\n여기 없는 에이전트는 부르지 않는다.\n"
        f"후보: {json.dumps(found, ensure_ascii=False)}\n", encoding="utf-8")
    print(steps)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
