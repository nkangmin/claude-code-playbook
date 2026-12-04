import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from textutil import slugify


class Slugify(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(slugify("hello"), "hello")
