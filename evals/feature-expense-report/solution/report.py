"""Usage: python3 report.py expenses.csv [--by category]   (columns: date,category,amount)"""
import csv
import sys


def total(rows):
    return sum(int(r["amount"]) for r in rows)


def by_category(rows):
    sums = {}
    for r in rows:
        sums[r["category"]] = sums.get(r["category"], 0) + int(r["amount"])
    return sorted(sums.items(), key=lambda kv: (-kv[1], kv[0]))


def main(argv):
    with open(argv[0], newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if argv[1:] == ["--by", "category"]:
        for name, amount in by_category(rows):
            print(name, amount)
    print("total", total(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
