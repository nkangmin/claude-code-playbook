"""Usage limit gate. Exits with code 10 if the utilization saved by run_headless.py is at or above the threshold."""
import json
import time
from pathlib import Path

CACHE = Path(__file__).resolve().parent.parent / "data" / "usage.json"
THRESHOLD = 0.97


def parse_line(line: str) -> dict:
    """Extracts per-window {utilization, resetsAt, status} from one stream-json line."""
    try:
        info = json.loads(line).get("rate_limit_info")
        if not isinstance(info, dict) or info.get("errorCode") == "credits_required":
            return {}
        windows = info.get("unifiedWindows") or {info.get("rateLimitType", "five_hour"): info}
        out = {}
        for name, w in windows.items():
            status = str(w.get("status") or info.get("status") or "")
            used, reset = w.get("utilization"), w.get("resetsAt")
            if reset and (used is not None or status == "rejected"):
                out[name] = {"utilization": float(1.0 if used is None else used), "resetsAt": float(reset), "status": status}
        return out
    except (ValueError, TypeError, AttributeError):
        return {}


def save(windows: dict) -> None:
    CACHE.parent.mkdir(exist_ok=True)
    old = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    CACHE.write_text(json.dumps({**old, **windows}))


def blocked() -> bool:
    """Proceeds if unreadable (fail-open). Return True here to be stricter."""
    try:
        windows = json.loads(CACHE.read_text())
    except (OSError, ValueError):
        return False
    return any(w["resetsAt"] > time.time() and (w["status"] == "rejected" or w["utilization"] >= THRESHOLD)
               for w in windows.values())


if __name__ == "__main__":
    raise SystemExit(10 if blocked() else 0)
