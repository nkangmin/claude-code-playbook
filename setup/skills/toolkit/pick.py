"""Mark `npx skills find` results that /toolkit may install without asking.

  npx skills find "<query>" </dev/null | python3 pick.py [~/.claude/toolkit.json]

Prints one JSON line per result: {"package", "skill", "installs", "auto"}.
`auto` is true when consent.install is "trusted" and the owner is in trusted_owners
or installs >= min_installs. Anything else is asked first.
With --official it prints only `package@skill installs` for official results
(owner in trusted_owners, installs >= official_min_installs, default 1000).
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


def is_official(item, config):
    """Owner in trusted_owners and installs >= official_min_installs (default 1000)."""
    owners = [o.lower() for o in config.get("trusted_owners", DEFAULTS["trusted_owners"])]
    return item["owner"].lower() in owners and item["installs"] >= int(config.get("official_min_installs", 1000))


def main(argv):
    args = list(argv)
    official = "--official" in args
    if official:
        args.remove("--official")
    path = Path(args[0]).expanduser() if args else Path.home() / ".claude" / "toolkit.json"
    try:
        config = json.loads(path.read_text())
    except (OSError, ValueError):
        config = {}
    pol = policy(config)
    for item in parse(sys.stdin.read()):
        if official:
            # One short line per kept result, so searches add little to the context.
            if is_official(item, config):
                print(f"{item['package']}@{item['skill']} {item['installs']}")
            continue
        print(json.dumps({"package": item["package"], "skill": item["skill"], "installs": item["installs"],
                          "auto": is_auto(item, pol)}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
