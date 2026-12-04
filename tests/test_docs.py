import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import check_docs  # noqa: E402


class Docs(unittest.TestCase):
    def test_no_broken_local_links(self):
        self.assertEqual(check_docs.broken_links(), [])

    def test_finds_links_and_claude_flags(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "docs").mkdir()
            (root / "README.md").write_text("[a](docs/x.md) [b](https://x.io) `claude -p hi --max-turns 3`\n"
                                            "`python3 install.py --apply`\n", encoding="utf-8")
            self.assertEqual(check_docs.broken_links(root), ["README.md: docs/x.md"])
            self.assertEqual(check_docs.doc_flags(root), {"--max-turns": "README.md"})
