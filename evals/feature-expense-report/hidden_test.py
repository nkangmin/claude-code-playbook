import subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent


class Hidden(unittest.TestCase):
    def run_report(self, *args):
        with tempfile.TemporaryDirectory() as d:
            csv_path = Path(d) / "e.csv"
            csv_path.write_text("date,category,amount\n2026-12-01,food,1200\n2026-12-01,rent,50000\n"
                                "2026-12-02,food,800\n2026-12-03,books,2000\n2026-12-04,taxi,2000\n", encoding="utf-8")
            return subprocess.run([sys.executable, str(ROOT / "report.py"), str(csv_path), *args],
                                  capture_output=True, text=True, check=True).stdout.split("\n")

    def test_by_category(self):
        self.assertEqual(self.run_report("--by", "category"),
                         ["rent 50000", "books 2000", "food 2000", "taxi 2000", "total 56000", ""])

    def test_plain_total_unchanged(self):
        self.assertEqual(self.run_report(), ["total 56000", ""])
