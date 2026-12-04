import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from cache import TTLCache


class Clock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


class Hidden(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()

    def test_get_counts_as_use(self):
        c = TTLCache(2, 100, self.clock)
        c.put("a", 1); c.put("b", 2)
        c.get("a")
        c.put("c", 3)
        self.assertEqual((c.get("a"), c.get("b"), c.get("c")), (1, None, 3))

    def test_update_existing_does_not_evict(self):
        c = TTLCache(2, 100, self.clock)
        c.put("a", 1); c.put("b", 2); c.put("a", 9)
        self.assertEqual((c.get("a"), c.get("b"), len(c)), (9, 2, 2))

    def test_expiry_is_exact_and_frees_space(self):
        c = TTLCache(2, 10, self.clock)
        c.put("a", 1)
        self.clock.now = 9.99
        self.assertEqual(c.get("a"), 1)
        self.clock.now = 10
        self.assertIsNone(c.get("a"))
        self.assertEqual(len(c), 0)
        c.put("b", 2); c.put("c", 3)
        self.assertEqual((c.get("b"), c.get("c")), (2, 3))

    def test_expired_entries_go_before_live_ones(self):
        c = TTLCache(2, 10, self.clock)
        c.put("old", 1)
        self.clock.now = 5
        c.put("live", 2)
        self.clock.now = 6
        c.get("old")  # old is now the most recently used, live the least
        self.clock.now = 12
        c.put("new", 3)  # must drop the expired old, not the live LRU entry
        self.assertEqual((c.get("live"), c.get("new"), c.get("old")), (2, 3, None))

    def test_len_counts_only_live_entries(self):
        c = TTLCache(3, 10, self.clock)
        c.put("a", 1); c.put("b", 2)
        self.clock.now = 5
        c.put("c", 3)
        self.clock.now = 10
        self.assertEqual(len(c), 1)

    def test_put_restarts_ttl(self):
        c = TTLCache(2, 10, self.clock)
        c.put("a", 1)
        self.clock.now = 8
        c.put("a", 2)
        self.clock.now = 15
        self.assertEqual(c.get("a"), 2)

    def test_bad_arguments(self):
        for capacity, ttl in [(0, 10), (2, 0), (-1, 5)]:
            with self.assertRaises(ValueError):
                TTLCache(capacity, ttl, self.clock)
