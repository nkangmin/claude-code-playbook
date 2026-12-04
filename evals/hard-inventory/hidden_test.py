import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from inventory import Inventory, OutOfStock


class OriginalBehaviour(unittest.TestCase):  # the starting tests, unchanged, so editing them does not help

    def test_add_and_remove_are_case_insensitive(self):
        inv = Inventory()
        inv.add("ab-1", 5)
        inv.remove("AB-1", 2)
        self.assertEqual(inv.level("Ab-1"), 3)

    def test_cannot_go_negative(self):
        inv = Inventory()
        inv.add("X", 1)
        with self.assertRaises(OutOfStock):
            inv.remove("x", 2)
        self.assertEqual(inv.level("X"), 1)

    def test_quantity_must_be_positive(self):
        with self.assertRaises(ValueError):
            Inventory().add("X", 0)

    def test_reserve_happy_path(self):
        inv = Inventory()
        inv.add("A", 2)
        inv.add("B", 2)
        inv.reserve([("a", 1), ("b", 2)])
        self.assertEqual((inv.level("A"), inv.level("B")), (1, 0))


class Hidden(unittest.TestCase):
    def setUp(self):
        self.inv = Inventory()
        self.inv.add("A", 2)
        self.inv.add("B", 1)
        self.before = list(self.inv.log)

    def assertUnchanged(self):
        self.assertEqual((self.inv.level("A"), self.inv.level("B")), (2, 1))
        self.assertEqual(self.inv.log, self.before)

    def test_all_or_nothing(self):
        with self.assertRaises(OutOfStock) as caught:
            self.inv.reserve([("A", 2), ("B", 5)])
        self.assertIn("B", str(caught.exception))
        self.assertUnchanged()

    def test_duplicate_lines_are_summed(self):
        with self.assertRaises(OutOfStock):
            self.inv.reserve([("a", 1), ("A", 2)])
        self.assertUnchanged()
        self.inv.reserve([("a", 1), ("A", 1)])
        self.assertEqual(self.inv.level("A"), 0)

    def test_bad_quantity_changes_nothing(self):
        for order in ([("A", 1), ("B", 0)], [("A", 1), ("B", -1)]):
            with self.assertRaises(ValueError):
                self.inv.reserve(order)
            self.assertUnchanged()

    def test_unknown_sku(self):
        with self.assertRaises(OutOfStock):
            self.inv.reserve([("A", 1), ("ZZ", 1)])
        self.assertUnchanged()

    def test_log_has_one_reserve_entry(self):
        self.inv.reserve([("a", 1), ("b", 1)])
        self.assertEqual(self.inv.log[len(self.before):], [("reserve", "A", 1), ("reserve", "B", 1)])

    def test_empty_order(self):
        self.inv.reserve([])
        self.assertUnchanged()
