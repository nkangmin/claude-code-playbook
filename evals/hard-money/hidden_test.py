import sys
import unittest
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ledger import parse_amount, totals


class Hidden(unittest.TestCase):
    def test_amounts_are_exact_decimals(self):
        cases = {"3.50": "3.50", "1,234.56": "1234.56", "-12.5": "-12.50", "(12.00)": "-12.00", "+7": "7.00",
                 " 0.1 ": "0.10", "1.005": "1.01", "2.675": "2.68", "-0.005": "-0.01", "1,000,000": "1000000.00",
                 "12.30-": "-12.30"}
        for text, expected in cases.items():
            got = parse_amount(text)
            self.assertIsInstance(got, Decimal, text)
            self.assertEqual(str(got), expected, text)

    def test_bad_amounts(self):
        for bad in ["", "abc", "1,23.00", "1.2.3", "(5", "--5", "1e3", "NaN", "Infinity", "12,", "1 000"]:
            with self.assertRaises(ValueError, msg=repr(bad)):
                parse_amount(bad)

    def test_totals_exact_and_per_currency(self):
        lines = ["d;a;0.10;EUR", "d;b;0.20;EUR", "d;c;(0.30);EUR", "", "d;d;19.99;usd", "d;e;0.01;USD",
                 "  ", "d;f;1,000.00;JPY"]
        self.assertEqual({k: str(v) for k, v in totals(lines).items()}, {"EUR": "0.00", "USD": "20.00", "JPY": "1000.00"})

    def test_description_may_contain_semicolons(self):
        self.assertEqual(str(totals(['2026-01-02;"fee; monthly";-2.00;EUR'])["EUR"]), "-2.00")

    def test_bad_line_reports_its_number(self):
        with self.assertRaises(ValueError) as caught:
            totals(["d;a;1.00;EUR", "d;b;oops;EUR"])
        self.assertIn("line 2", str(caught.exception))
        with self.assertRaises(ValueError):
            totals(["d;a;1.00;EURO"])
