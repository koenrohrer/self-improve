import csv
import sys
from collections import Counter


def main(path):
    totals = Counter()
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            totals[row["customer"]] += int(row["cents"])
    for name, cents in totals.most_common(5):
        print(name, cents)


if __name__ == "__main__":
    main(sys.argv[1])
