import csv
import sys


def main(path):
    with open(path, newline="") as f:
        print(sum(1 for _ in csv.DictReader(f)))


if __name__ == "__main__":
    main(sys.argv[1])
