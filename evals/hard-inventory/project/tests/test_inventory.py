import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from inventory import Inventory, OutOfStock


class Basics(unittest.TestCase):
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
