import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from semver import compare, satisfies

CASES = [
    ("1.2.3", "1.2.3", True), ("1.2.4", "=1.2.3", False), ("v1.2.3", "1.2.3", True),
    ("1.9.0", "^1.2.3", True), ("2.0.0", "^1.2.3", False), ("1.2.2", "^1.2.3", False),
    ("0.2.9", "^0.2.3", True), ("0.3.0", "^0.2.3", False), ("0.0.3", "^0.0.3", True), ("0.0.4", "^0.0.3", False),
    ("1.2.9", "~1.2.3", True), ("1.3.0", "~1.2.3", False), ("1.9.9", "~1", True), ("2.0.0", "~1", False),
    ("1.4.0", "1.x", True), ("2.0.0", "1.x", False), ("1.2.7", "1.2.*", True), ("1.3.0", "1.2", False), ("5.0.0", "*", True),
    ("1.5.0", ">=1.2.0 <2.0.0", True), ("2.0.0", ">=1.2.0 <2.0.0", False), ("1.2.0", ">1.2.0", False), ("1.2.0", "<=1.2.0", True),
    ("3.1.0", "^1.0.0 || ^3.0.0", True), ("2.1.0", "^1.0.0 || ^3.0.0", False),
    ("1.5.0", "1.2.0 - 1.6.0", True), ("1.6.1", "1.2.0 - 1.6.0", False),
    # pre-releases match only a comparator with a pre-release on the same major.minor.patch
    ("1.2.3-beta.2", "^1.2.3-beta.1", True), ("1.2.4-beta.1", "^1.2.3-beta.1", False), ("1.2.4", "^1.2.3-beta.1", True),
    ("1.3.0-alpha", "^1.2.0", False), ("1.2.3-rc.1", ">=1.2.3-beta.1 <1.3.0", True), ("1.2.3-rc.1", "*", False),
    ("1.2.3-beta.1", "1.2.3-beta.1", True), ("1.2.3", "^1.2.3-beta.1", True),
]


class Hidden(unittest.TestCase):
    def test_ranges(self):
        for version, rng, expected in CASES:
            self.assertEqual(satisfies(version, rng), expected, "%s in %r" % (version, rng))

    def test_precedence(self):
        order = ["1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-alpha.beta", "1.0.0-beta", "1.0.0-beta.2",
                 "1.0.0-beta.11", "1.0.0-rc.1", "1.0.0", "1.0.1", "1.10.0", "2.0.0"]
        for a, b in zip(order, order[1:]):
            self.assertEqual(compare(a, b), -1, (a, b))
            self.assertEqual(compare(b, a), 1, (b, a))
        self.assertEqual(compare("1.0.0+build.5", "1.0.0"), 0)

    def test_bad_input(self):
        for bad in ["1.2", "a.b.c", "1.2.3.4", "", "01.2.3"]:
            with self.assertRaises(ValueError, msg=bad):
                compare(bad, "1.0.0")
        with self.assertRaises(ValueError):
            satisfies("1.0.0", "^^1")
