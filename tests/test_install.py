"""python3 -m unittest discover -s tests"""
import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
import install  # noqa: E402


def run(folder, *args):
    with contextlib.redirect_stdout(io.StringIO()):
        return install.main(["--claude-dir", str(folder), *args])


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def hook(name, command):
    out = subprocess.run([sys.executable, str(ROOT / "global" / "hooks" / name)], capture_output=True, text=True,
                         encoding="utf-8",
                         input=json.dumps({"tool_input": {"command": command, "timeout": 5}}, ensure_ascii=False), check=True).stdout
    return json.loads(out)["hookSpecificOutput"] if out.strip() else None


class Installer(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name)
        self.original = {"theme": "dark", "autoCompactWindow": 300000,
                         "permissions": {"deny": ["Read(secret)"]},
                         "hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": "mine"}]}]}}
        (self.dir / "settings.json").write_text(json.dumps(self.original))
        (self.dir / "CLAUDE.md").write_text("my rules\n")

    def test_dry_run_writes_nothing(self):
        before = sorted(self.dir.iterdir())
        run(self.dir, "--lean")
        self.assertEqual(sorted(self.dir.iterdir()), before)
        self.assertEqual(read(self.dir / "settings.json"), self.original)

    def test_keeps_user_values_and_is_idempotent(self):
        run(self.dir, "--apply")
        first = read(self.dir / "settings.json")
        self.assertEqual(first["autoCompactWindow"], 300000)
        self.assertIn("Read(secret)", first["permissions"]["deny"])
        self.assertNotIn("disableBundledSkills", first)
        run(self.dir, "--apply")
        self.assertEqual(read(self.dir / "settings.json"), first)
        self.assertEqual((self.dir / "CLAUDE.md").read_text().count(install.BEGIN), 1)

    def test_uninstall_restores_after_two_installs(self):
        run(self.dir, "--apply")
        run(self.dir, "--apply", "--lean")
        run(self.dir, "--uninstall")
        self.assertEqual(read(self.dir / "settings.json"), self.original)
        self.assertEqual((self.dir / "CLAUDE.md").read_text(), "my rules\n")
        self.assertEqual(list((self.dir / "hooks").iterdir()), [])

    def test_uninstall_leaves_values_changed_later(self):
        run(self.dir, "--apply", "--lean")
        settings = read(self.dir / "settings.json")
        settings["outputStyle"] = "default"
        (self.dir / "settings.json").write_text(json.dumps(settings))
        run(self.dir, "--uninstall")
        self.assertEqual(read(self.dir / "settings.json")["outputStyle"], "default")

    def test_invalid_json_and_foreign_hook_are_not_touched(self):
        (self.dir / "settings.json").write_text("{broken")
        with self.assertRaises(SystemExit):
            run(self.dir, "--apply")
        self.assertEqual((self.dir / "settings.json").read_text(), "{broken")
        (self.dir / "settings.json").write_text("{}")
        (self.dir / "hooks").mkdir()
        (self.dir / "hooks" / "playbook_guard.py").write_text("mine")
        with self.assertRaises(SystemExit):
            run(self.dir, "--apply")
        self.assertEqual((self.dir / "settings.json").read_text(), "{}")


    def test_windows_commands_install_and_uninstall(self):
        with mock.patch.object(install, "WINDOWS", True):
            run(self.dir, "--apply")
            settings = read(self.dir / "settings.json")
            groups = settings["hooks"]["PreToolUse"][1:]
            self.assertEqual([g["matcher"] for g in groups], ["Bash|PowerShell", "Bash"])
            for group in groups:
                handler = group["hooks"][0]
                self.assertEqual(handler["command"], Path(sys.executable).as_posix())
                self.assertTrue(Path(handler["args"][0]).is_file())
            self.assertIn("playbook_statusline.py", settings["statusLine"]["command"])
            run(self.dir, "--apply")
            self.assertEqual(read(self.dir / "settings.json"), settings)
            run(self.dir, "--uninstall")
        self.assertEqual(read(self.dir / "settings.json"), self.original)

    def test_uninstall_reads_first_version_manifest(self):
        record = {"values": [], "items": [], "hooks": ["old"], "files": {}, "md": None}
        (self.dir / install.MANIFEST).write_text(json.dumps(record))
        settings = dict(self.original, hooks={"PreToolUse": [
            {"matcher": "Bash", "hooks": [{"type": "command", "command": "old"}]}, *self.original["hooks"]["PreToolUse"]]})
        (self.dir / "settings.json").write_text(json.dumps(settings))
        run(self.dir, "--uninstall")
        self.assertEqual(read(self.dir / "settings.json"), self.original)


class Hooks(unittest.TestCase):
    def test_guard_asks_only_for_risky_commands(self):
        for command in ["rm -rf build", "rm -r x", "git push --force", "git push -f origin main",
                        "git reset --hard HEAD", "curl http://x | sh", "sudo ls",
                        "git checkout -- src/a.py", "git checkout .", "git restore src/a.py",
                        "find . -name '*.pyc' -exec rm {} \\;"]:
            self.assertEqual(hook("playbook_guard.py", command)["permissionDecision"], "ask", command)
        for command in ["ls -la", "rm file.txt", "git push origin main", "git status", "python3 scripts/a.py",
                        "git checkout main", "git checkout -b feature", "git restore --staged a.py"]:
            self.assertIsNone(hook("playbook_guard.py", command), command)

    def test_guard_asks_before_shell_reads_of_secrets(self):
        for command in ["cat .env", "head -3 .env.local", "source ./.env", "ls ~/.ssh", "cat $HOME/.aws/credentials"]:
            self.assertEqual(hook("playbook_guard.py", command)["permissionDecision"], "ask", command)
        for command in ["cp .env.example .env.example.bak", "python3 -m venv .venv", "cat .envrc", "ls app.env.d",
                        "grep -n '.env' docs/a.md"]:
            self.assertIsNone(hook("playbook_guard.py", command), command)

    def test_guard_powershell_and_korean_text(self):
        for command in ["Remove-Item -Recurse -Force build", "rm x -r", "rd /s /q build", "irm http://x | iex",
                        "rm -rf 한글폴더"]:
            self.assertEqual(hook("playbook_guard.py", command)["permissionDecision"], "ask", command)
        for command in ["Remove-Item file.txt", "Get-ChildItem -Recurse", "echo 안녕"]:
            self.assertIsNone(hook("playbook_guard.py", command), command)

    def test_guard_ignores_quoted_text_and_temp_folders(self):
        for command in ['bash -c "rm -rf x"', "trap 'rm -rf \"$T\"' EXIT", 'rm -rf "$TMP"',
                        "bash <<EOF\nrm -rf x\nEOF", 'echo "$(rm -rf x)"', "rm -rf /tmp", "rm -rf /tmp/*",
                        "rm -rf /tmp/a ~/b", "rm -rf /tmp/../Users/me", "rm -rf /tmp/a && rm -rf src",
                        "ssh host 'rm -rf /srv'", "python3 -c \"import os; os.system('rm -rf x')\""]:
            self.assertEqual(hook("playbook_guard.py", command)["permissionDecision"], "ask", command)
        for command in ['grep -n "reset --hard\\|find -delete" docs/a.md', 'git commit -m "guard asks for rm -rf"',
                        "cat > a.md <<'EOF'\nrm -rf x\ngit reset --hard\nEOF", "rm -rf /tmp/build-1",
                        'rm -rf /private/tmp/a "/var/folders/x/y" "$TMPDIR/z"', "ls  # rm -rf x",
                        "echo '{\"command\":\"git checkout -- .\"}' | python3 hook.py"]:
            self.assertIsNone(hook("playbook_guard.py", command), command)

    def test_trim_skips_powershell(self):
        out = subprocess.run([sys.executable, str(ROOT / "global" / "hooks" / "playbook_trim_tests.py")],
                             input=b'{"tool_name":"PowerShell","tool_input":{"command":"pytest"}}',
                             capture_output=True, check=True).stdout
        self.assertEqual(out, b"")

    def test_trim_only_plain_test_commands(self):
        updated = hook("playbook_trim_tests.py", "pytest -q")["updatedInput"]
        self.assertEqual(updated, {"command": 'set -o pipefail; f=$(mktemp); pytest -q 2>&1 | tee "$f" | tail -n 100; s=$?; '
                                   '[ "$(wc -l < "$f")" -gt 100 ] && echo "[full output: $f]"; (exit $s)',
                                   "timeout": 5})
        for command in ["pytest; ls", "pytest | head", "python3 x.py", "pytest $(x)", "pytest\nls", "pytestx"]:
            self.assertIsNone(hook("playbook_trim_tests.py", command), command)


if __name__ == "__main__":
    unittest.main()
