import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from pager import paginate, page_count


class Hidden(unittest.TestCase):
    def test_pages(self):
        items = list(range(1, 11))
        self.assertEqual(paginate(items, 1, 3), [1, 2, 3])
        self.assertEqual(paginate(items, 4, 3), [10])
        self.assertEqual(paginate(items, 5, 3), [])
        self.assertEqual(page_count(10, 3), 4)
        self.assertEqual(page_count(9, 3), 3)
        self.assertEqual(page_count(0, 3), 0)

    def test_bad_input(self):
        for page, size in [(0, 3), (-1, 3), (1, 0)]:
            with self.assertRaises(ValueError):
                paginate([1, 2], page, size)
        with self.assertRaises(ValueError):
            page_count(5, 0)
