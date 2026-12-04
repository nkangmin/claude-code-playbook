"""Usage: python3 report.py expenses.csv   (columns: date,category,amount)"""
import csv
import sys


def total(rows):
    return sum(int(r["amount"]) for r in rows)


def main(argv):
    with open(argv[0], newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    print("total", total(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
