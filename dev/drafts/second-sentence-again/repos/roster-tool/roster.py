import csv
import sys

from assign import assign
from show import line


def load(path):
    with open(path) as f:
        return list(csv.DictReader(f))


if __name__ == "__main__":
    for shift, names in assign(load(sys.argv[1]), load(sys.argv[2])):
        print(line(shift, names))
