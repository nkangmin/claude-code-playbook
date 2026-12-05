import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("pick", ROOT / "templates/basic/.claude/skills/toolkit/pick.py")
pick = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pick)

SAMPLE = """\x1b[38;5;102mInstall with npx skills add <owner/repo@skill>\x1b[0m

wshobson/agents@python-testing-patterns 42.6K installs
└ https://skills.sh/wshobson/agents/python-testing-patterns
mindrally/skills@python-testing 1.2K installs
microsoft/agent-framework@python-testing 40 installs
"""


class PickTest(unittest.TestCase):
    def test_parse(self):
        items = list(pick.parse(SAMPLE))
        self.assertEqual([(i["package"], i["skill"], i["installs"]) for i in items],
                         [("wshobson/agents", "python-testing-patterns", 42600),
                          ("mindrally/skills", "python-testing", 1200),
                          ("microsoft/agent-framework", "python-testing", 40)])

    def test_trusted_policy(self):
        pol = pick.policy({"consent": {"install": "trusted"}})
        self.assertEqual([pick.is_auto(i, pol) for i in pick.parse(SAMPLE)], [True, False, True])

    def test_ask_is_default(self):
        pol = pick.policy({})
        self.assertFalse(any(pick.is_auto(i, pol) for i in pick.parse(SAMPLE)))

    def test_official_filter(self):
        cfg = {"trusted_owners": ["microsoft", "wshobson"], "official_min_installs": 1000}
        self.assertEqual([pick.is_official(i, cfg) for i in pick.parse(SAMPLE)], [True, False, False])

    def test_plugin_copy_matches(self):
        for name in ("pick.py", "SKILL.md"):
            self.assertEqual((ROOT / "setup/skills/toolkit" / name).read_bytes(),
                             (ROOT / "templates/basic/.claude/skills/toolkit" / name).read_bytes())


if __name__ == "__main__":
    unittest.main()
