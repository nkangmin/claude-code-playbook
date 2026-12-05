"""Switch local skills to one task kind (for example "coding" or "docs").

  python3 switch.py <kind> [--apply] [--config ~/.claude/toolkit.json] [--home ~/.claude]

Reads `kinds` from toolkit.json: {"<kind>": {"skills": [...], "connectors": [...],
"account_skills": [...]}}. Skills of this kind go on (moved from skills-off/ to skills/);
skills listed only under other kinds go off (moved to skills-off/). Items in `keep` never go
off. Without --apply it only prints the plan. Prints one JSON object: skills_on, skills_off,
missing (listed but not installed), connectors_on, connectors_off, account_skills_on,
account_skills_off. Connectors and account skills are switched by the caller (app tools or
the user), not here.
"""
import json
import shutil
import sys
from pathlib import Path


def plan(config, kind, installed_on, installed_off):
    kinds = config.get("kinds", {})
    if kind not in kinds:
        raise KeyError(f"unknown kind {kind!r}; known: {sorted(kinds)}")
    keep = set(config.get("keep", []))
    mine = kinds[kind]
    others = [v for k, v in kinds.items() if k != kind]

    def other(field):
        names = set()
        for v in others:
            names.update(v.get(field, []))
        return names - set(mine.get(field, [])) - keep

    want = set(mine.get("skills", []))
    return {
        "kind": kind,
        "skills_on": sorted(want & set(installed_off)),
        "skills_off": sorted(other("skills") & set(installed_on)),
        "missing": sorted(want - set(installed_on) - set(installed_off)),
        "connectors_on": sorted(mine.get("connectors", [])),
        "connectors_off": sorted(other("connectors")),
        "account_skills_on": sorted(mine.get("account_skills", [])),
        "account_skills_off": sorted(other("account_skills")),
    }


def listdir(path):
    return [p.name for p in path.iterdir() if p.is_dir()] if path.is_dir() else []


def apply(result, home):
    on, off = home / "skills", home / "skills-off"
    off.mkdir(exist_ok=True)
    for name in result["skills_on"]:
        if not (on / name).exists():
            shutil.move(str(off / name), str(on / name))
    for name in result["skills_off"]:
        if not (off / name).exists():
            shutil.move(str(on / name), str(off / name))


def main(argv):
    args = list(argv)
    do_apply = "--apply" in args
    if do_apply:
        args.remove("--apply")
    home = Path.home() / ".claude"
    config_path = None
    for flag in ("--config", "--home"):
        if flag in args:
            i = args.index(flag)
            value = Path(args[i + 1]).expanduser()
            del args[i:i + 2]
            if flag == "--config":
                config_path = value
            else:
                home = value
    if len(args) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    config = json.loads((config_path or home / "toolkit.json").read_text())
    try:
        result = plan(config, args[0], listdir(home / "skills"), listdir(home / "skills-off"))
    except KeyError as e:
        print(e.args[0], file=sys.stderr)
        return 2
    if do_apply:
        apply(result, home)
    result["applied"] = do_apply
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
