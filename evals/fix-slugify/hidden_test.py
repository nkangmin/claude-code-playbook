import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from textutil import slugify


class Hidden(unittest.TestCase):
    def test_cases(self):
        for given, want in [("Hello, World!", "hello-world"), ("  a  b  ", "a-b"), ("Q&A -- 2026", "q-a-2026"),
                            ("이력서 작성 팁", "이력서-작성-팁"), ("---", ""), ("snake_case name", "snake-case-name")]:
            self.assertEqual(slugify(given), want, given)
