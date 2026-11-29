#!/usr/bin/env python3
"""Install the playbook's user-wide Claude Code setup. Standard library only.

  python3 install.py                 show what would change (writes nothing)
  python3 install.py --apply         install the safe profile
  python3 install.py --apply --lean  also install the aggressive token savers
  python3 install.py --uninstall     remove what this installer added
  --lang ko   Korean CLAUDE.md rules      --claude-dir DIR   default ~/.claude

Existing values are never overwritten: only missing keys and list items are added.
"""
import argparse
import hashlib
import json
import os
import shutil
import sys
import time
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "global"
BEGIN, END = "<!-- playbook:begin -->", "<!-- playbook:end -->"
MANIFEST = "playbook-manifest.json"
HOOKS = ["playbook_guard.py", "playbook_trim_tests.py", "playbook_statusline.py"]


def profile(lean, command):
    """(scalar values, list items, hook commands) to add. command(name) builds a hook command line."""
    values = {
        ("autoCompactWindow",): 200000,
        ("env", "MAX_MCP_OUTPUT_TOKENS"): "12000",
        ("statusLine",): {"type": "command", "command": command("playbook_statusline.py")},
    }
    lists = {("permissions", "deny"): ["Read(**/.env)", "Read(~/.ssh/**)", "Read(~/.aws/**)"]}
    hooks = [command("playbook_guard.py"), command("playbook_trim_tests.py")]
    if lean:
        values.update({
            ("autoCompactWindow",): 150000,
            ("bashOutputMaxChars",): 15000,
            ("env", "CLAUDE_CODE_FILE_READ_MAX_OUTPUT_TOKENS"): "15000",
            ("env", "CLAUDE_CODE_SUBAGENT_MODEL"): "haiku",
            ("outputStyle",): "Concise",
            ("disableBundledSkills",): True,
            ("disableWorkflows",): True,
            ("enableArtifact",): False,
            ("syncClaudeAiSkills",): False,
            ("syncClaudeAiPlugins",): False,
            ("includeGitInstructions",): False,
            ("awaySummaryEnabled",): False,
            ("autoDreamEnabled",): False,
        })
    return values, lists, hooks


def parent(settings, path):
    node = settings
    for key in path[:-1]:
        node = node.setdefault(key, {})
        if not isinstance(node, dict):
            raise SystemExit("settings.json: '%s' is not an object; nothing was changed." % key)
    return node


def has_hook(settings, command):
    return any(h.get("command") == command
               for group in settings.get("hooks", {}).get("PreToolUse", [])
               for h in group.get("hooks", []))


def merge(settings, lean, command, record):
    values, lists, hooks = profile(lean, command)
    changes = []
    for path, value in values.items():
        node, key, name = parent(settings, path), path[-1], ".".join(path)
        if key not in node:
            node[key] = value
            record["values"].append([list(path), value])
            changes.append("add %s = %s" % (name, json.dumps(value)))
        elif node[key] != value:
            changes.append("keep your %s = %s" % (name, json.dumps(node[key])))
    for path, items in lists.items():
        target = parent(settings, path).setdefault(path[-1], [])
        for item in items:
            if item not in target:
                target.append(item)
                record["items"].append([list(path), item])
                changes.append("add %s: %s" % (".".join(path), item))
    for cmd in hooks:
        if not has_hook(settings, cmd):
            settings.setdefault("hooks", {}).setdefault("PreToolUse", []).append(
                {"matcher": "Bash", "hooks": [{"type": "command", "command": cmd}]})
            record["hooks"].append(cmd)
            changes.append("add PreToolUse hook: %s" % cmd)
    return changes


def unmerge(settings, record):
    """Remove only what we added and the user has not changed since."""
    for path, value in record["values"]:
        node = parent(settings, path)
        if node.get(path[-1]) == value:
            del node[path[-1]]
    for path, item in record["items"]:
        target = parent(settings, path).get(path[-1], [])
        if item in target:
            target.remove(item)
    groups = settings.get("hooks", {}).get("PreToolUse", [])
    for group in groups:
        group["hooks"] = [h for h in group.get("hooks", []) if h.get("command") not in record["hooks"]]
    if "hooks" in settings:
        settings["hooks"]["PreToolUse"] = [g for g in groups if g["hooks"]]
        if not settings["hooks"]["PreToolUse"]:
            del settings["hooks"]["PreToolUse"]
    # drop containers that became empty
    for outer, inner in (("permissions", "deny"), (None, "permissions"), (None, "env"), (None, "hooks")):
        node = settings.get(outer, {}) if outer else settings
        if inner in node and not node[inner]:
            del node[inner]


def load_json(path, default):
    if not path.exists():
        return default
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        raise SystemExit("%s is not valid JSON (%s); nothing was changed." % (path, error))
    if not isinstance(data, dict):
        raise SystemExit("%s is not a JSON object; nothing was changed." % path)
    return data


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(text, encoding="utf-8")
    if path.exists():
        shutil.copymode(path, temp)
    os.replace(temp, path)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def backup(root):
    base = root / "backups" / ("playbook-" + time.strftime("%Y%m%d-%H%M%S"))
    folder, number = base, 1
    while folder.exists():
        number += 1
        folder = base.with_name("%s-%d" % (base.name, number))
    folder.mkdir(parents=True)
    for name in ("settings.json", "CLAUDE.md", MANIFEST):
        if (root / name).exists():
            shutil.copy2(root / name, folder / name)
    # claude.ai sync folders can be removed by the lean profile
    for name in ("skills/synced", "plugins/synced"):
        if (root / name).is_dir():
            shutil.copytree(root / name, folder / name, symlinks=True)
    return folder


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--apply", action="store_true")
    mode.add_argument("--uninstall", action="store_true")
    ap.add_argument("--lean", action="store_true")
    ap.add_argument("--lang", choices=["en", "ko"], default="en")
    ap.add_argument("--claude-dir", default=os.environ.get("CLAUDE_CONFIG_DIR") or "~/.claude")
    args = ap.parse_args(argv)

    root = Path(args.claude_dir).expanduser().resolve()
    settings_path, md_path, manifest_path = root / "settings.json", root / "CLAUDE.md", root / MANIFEST
    settings = load_json(settings_path, {})
    record = load_json(manifest_path, {"values": [], "items": [], "hooks": [], "files": {}, "md": None})
    md = md_path.read_text(encoding="utf-8") if md_path.exists() else ""

    if args.uninstall:
        if not manifest_path.exists():
            print("Nothing installed by this script in %s." % root)
            return 0
        print("Backup: %s" % backup(root))
        unmerge(settings, record)
        write(settings_path, json.dumps(settings, indent=2, ensure_ascii=False) + "\n")
        if record["md"] and record["md"] in md:
            rest = md.replace(record["md"], "").strip()
            if rest:
                write(md_path, rest + "\n")
            else:
                md_path.unlink()
        for name, sha in record["files"].items():
            path = root / "hooks" / name
            if path.exists() and digest(path) == sha:
                path.unlink()
        manifest_path.unlink()
        print("Removed what the installer added. Values you changed afterwards were left alone.")
        return 0

    def command(name):
        default = Path("~/.claude").expanduser().resolve()
        folder = "$HOME/.claude" if root == default else str(root)
        return 'python3 "%s/hooks/%s"' % (folder, name)

    changes = merge(settings, args.lean, command, record)

    copies = []
    for name in HOOKS:
        source, target = SOURCE / "hooks" / name, root / "hooks" / name
        if target.exists() and digest(target) != digest(source) and digest(target) != record["files"].get(name):
            raise SystemExit("%s exists and was not installed by this script; nothing was changed." % target)
        if not target.exists() or digest(target) != digest(source):
            copies.append((source, target))
            changes.append("copy hooks/%s" % name)

    block = "%s\n%s%s\n" % (BEGIN, (SOURCE / ("CLAUDE.%s.md" % args.lang)).read_text(encoding="utf-8"), END)
    new_md = md
    if BEGIN not in md:
        new_md = (md.rstrip() + "\n\n" if md.strip() else "") + block
        record["md"] = block
        changes.append("append rules to CLAUDE.md (%s)" % args.lang)

    print("Target: %s" % root)
    for change in changes or ["nothing to change"]:
        print("  - " + change)
    if not args.apply:
        print("Dry run: nothing was written. Add --apply to install.")
        return 0
    if all(c.startswith("keep ") for c in changes):
        return 0

    root.mkdir(parents=True, exist_ok=True)
    print("Backup: %s" % backup(root))
    for source, target in copies:
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    for name in HOOKS:
        record["files"][name] = digest(root / "hooks" / name)
    write(manifest_path, json.dumps(record, indent=2, ensure_ascii=False) + "\n")
    write(settings_path, json.dumps(settings, indent=2, ensure_ascii=False) + "\n")
    if new_md != md:
        write(md_path, new_md)
    print("Installed. Start a new session to use it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
