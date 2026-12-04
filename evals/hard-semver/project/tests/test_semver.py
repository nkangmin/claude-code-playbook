import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from semver import parse, satisfies


class Semver(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(parse("1.2.3-beta.1"), (1, 2, 3, ("beta", 1)))

    def test_exact(self):
        self.assertTrue(satisfies("1.2.3", "1.2.3"))
