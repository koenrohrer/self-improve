import math
import sys


def dcg(grades, k):
    return sum((2 ** g - 1) / math.log2(i + 2) for i, g in enumerate(grades[:k]))


def ndcg(grades, k=10):
    best = dcg(sorted(grades, reverse=True), k)
    return dcg(grades, k) / best


if __name__ == "__main__":
    grades = [int(x) for x in sys.argv[1].split(",")]
    print(ndcg(grades))
