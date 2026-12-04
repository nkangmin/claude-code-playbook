import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import pager


class Pager(unittest.TestCase):
    def test_import(self):
        self.assertTrue(callable(pager.paginate))
