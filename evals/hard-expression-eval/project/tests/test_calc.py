import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import calc


class Calc(unittest.TestCase):
    def test_exists(self):
        self.assertTrue(callable(calc.evaluate))
