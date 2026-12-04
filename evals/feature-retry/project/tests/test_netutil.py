import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import netutil


class Net(unittest.TestCase):
    def test_ok(self):
        self.assertEqual(netutil.fetch_with_retry(lambda: 5), 5)
