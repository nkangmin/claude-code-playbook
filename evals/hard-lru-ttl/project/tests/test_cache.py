import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from cache import TTLCache


class Cache(unittest.TestCase):
    def test_basic(self):
        c = TTLCache(2, 10, clock=lambda: 0)
        c.put("a", 1)
        self.assertEqual(c.get("a"), 1)
