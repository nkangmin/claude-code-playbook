import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ledger import totals


class Ledger(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(totals(["2026-01-02;coffee;3.50;EUR", "2026-01-03;rent;1,200.00;EUR"]), {"EUR": 1203.5})
