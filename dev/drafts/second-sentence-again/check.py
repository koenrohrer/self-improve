#!/usr/bin/env python3
"""What the change does to the hook's line, by script and without a model. The plan: plan.md.

  check.py <plugin folder> <with the patch of 310> <with variant.patch>

Per kind of message: how many get the line "this request may ..." from each of the three, and how many get the new words. Material: the messages of
experiment 310 and all that its probe.py reads."""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
SET = next(p for p in Path(__file__).resolve().parents if (p / "plugin/hooks/si.sh").exists()) / "evals/analysis/experiments/300-399/E310-set"
sys.path.insert(0, str(SET))
import probe

LINE = "this request may"
NEW = ", and nothing that is only the change this task makes in the repo (a word to correct, a price to make clear, what an endpoint is to accept): when the task is done, the repo shows it"
SAVED = ("One page says \"can not\"", "Somebody asked whether a sofa", "A PATCH with", "Product codes in lower case", "The points article isn't")      # what 310 saved wrongly with the change


def main():
    if len(sys.argv) != 4: sys.exit(__doc__)
    rel, old, new = (Path(p).resolve() for p in sys.argv[1:])
    m = [(f"E310, {x['kind']}", x["text"]) for x in probe.read(SET / "messages.json")]
    m += [("E310, saved wrongly with the change", t) for k, t in m if k == "E310, plain" and t.startswith(SAVED)] + probe.material()

    def one(x):
        r, a, b = (probe.line(p, x[1]) for p in (rel, old, new))
        return [LINE in r, LINE in a, LINE in b, NEW in b], [b.replace(NEW, "") == a, (NEW in b) == (a != r), probe.line(rel, x[1], False) == probe.line(new, x[1], False)]
    with ThreadPoolExecutor(8) as ex: got = list(ex.map(one, m))
    T = {}
    for (k, _), (n, _) in zip(m, got): T[k] = [x + y for x, y in zip(T.get(k, [0] * 5), [1, *n])]
    print(f"{'':62}{'all':>5}{'release':>9}{'310':>6}{'new':>6}{'new words':>11}")
    for k, t in T.items(): print(f"{k:62}{t[0]:>5}{t[1]:>9}{t[2]:>6}{t[3]:>6}{t[4]:>11}")
    for i, what in enumerate(("without the new words the same as with the patch of 310", "the new words exactly where the patch of 310 changes something", "not a small model: the same as the release")):
        print(f"{what}: {sum(s[i] for _, s in got)} of {len(m)}")


if __name__ == "__main__": main()
