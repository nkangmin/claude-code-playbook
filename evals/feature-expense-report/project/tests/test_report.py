import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import report


class Report(unittest.TestCase):
    def test_total(self):
        self.assertEqual(report.total([{"amount": "3"}, {"amount": "4"}]), 7)
