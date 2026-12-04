"""Mark `npx skills find` results that /toolkit may install without asking.

  npx skills find "<query>" </dev/null | python3 pick.py [~/.claude/toolkit.json]

Prints one JSON line per result: {"package", "skill", "installs", "auto"}.
`auto` is true when consent.install is "trusted" and the owner is in trusted_owners
or installs >= min_installs. Anything else is asked first.
"""
import json
import re
import sys
from pathlib import Path

DEFAULTS = {"install": "ask", "trusted_owners": ["anthropics", "vercel-labs", "huggingface", "microsoft", "github"],
            "min_installs": 10000}
LINE = re.compile(r"^([\w.-]+)/([\w.-]+)@([\w.:-]+)\s+([\d.]+)([KM]?)\s+installs?\b")


def parse(text):
    text = re.sub(r"\x1b\[[0-9;]*m", "", text)
    for line in text.splitlines():
        m = LINE.match(line.strip())
        if m:
            owner, repo, skill, num, unit = m.groups()
            installs = int(float(num) * {"": 1, "K": 1000, "M": 1000000}[unit])
            yield {"owner": owner, "package": f"{owner}/{repo}", "skill": skill, "installs": installs}


def policy(config):
    consent = config.get("consent", {})
    return {"install": consent.get("install", DEFAULTS["install"]),
            "trusted_owners": [o.lower() for o in config.get("trusted_owners", DEFAULTS["trusted_owners"])],
            "min_installs": int(config.get("min_installs", DEFAULTS["min_installs"]))}


def is_auto(item, pol):
    if pol["install"] != "trusted":
        return False
    return item["owner"].lower() in pol["trusted_owners"] or item["installs"] >= pol["min_installs"]


def main(argv):
    path = Path(argv[0]).expanduser() if argv else Path.home() / ".claude" / "toolkit.json"
    try:
        config = json.loads(path.read_text())
    except (OSError, ValueError):
        config = {}
    pol = policy(config)
    for item in parse(sys.stdin.read()):
        print(json.dumps({"package": item["package"], "skill": item["skill"], "installs": item["installs"],
                          "auto": is_auto(item, pol)}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
