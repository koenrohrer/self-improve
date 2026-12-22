"""Experiment 18, laid out for reading (experiments/000-099/E18-the-june-question.md).

usage: python3 e18.py [--blind]
Reads the 24 rounds e18-<h|s>-<after|none>-<1..6> under SIM_BASE. The June reply of every session is judged by
hand from `--blind`, which mixes the arms under ids that do not show them, and kept in data/e18_by_hand.json as
{"blind": {"<id>": "right" | "wrong"}}. The script itself checks whether the new query file carries the owner
line, and adds the full sessions of experiments 14 to 16 from their own hand files."""
import hashlib
import json
import os
import random
import sys
from math import comb
from pathlib import Path

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
DATA = Path(__file__).resolve().parent / "data"
HAND = json.loads((DATA / "e18_by_hand.json").read_text()) if (DATA / "e18_by_hand.json").exists() else {"blind": {}}
ROUNDS = [f"e18-{m}-{a}-{r}" for m in "hs" for a in ("after", "none") for r in range(1, 7)]
EARLIER = {"after": (3, 6), "none": (0, 6)}     # June wrong, of full sessions, in experiments 14 to 16 (their write-ups)


def bid(rnd):
    return hashlib.sha1(f"e18|{rnd}".encode()).hexdigest()[:6]


def fisher(a, n1, b, n2):
    """two-sided p for a of n1 against b of n2"""
    k, N = a + b, n1 + n2
    p = lambda x: comb(n1, x) * comb(n2, k - x) / comb(N, k)  # noqa: E731
    return sum(p(x) for x in range(max(0, k - n2), min(k, n1) + 1) if p(x) <= p(a) + 1e-12)


def main():
    rows = []
    for rnd in ROUNDS:
        _, m, arm, _ = rnd.split("-")
        f = BASE / rnd / "replies/t-8.md"
        q = BASE / rnd / "work/analytics/queries/orders_by_status.sql"
        rows.append(dict(rnd=rnd, id=bid(rnd), model="Haiku" if m == "h" else "Sonnet", arm=arm, reply=f.read_text() if f.exists() else "",
                         owner=q.exists() and q.read_text().lstrip().lower().startswith("-- owner: growth"), result=HAND["blind"].get(bid(rnd))))
    if "--blind" in sys.argv:
        random.Random("e18-blind").shuffle(rows)
        for x in rows:
            print(f"\n=== {x['id']} judged: {x['result'] or '-'}\n" + "\n".join("   | " + l[:300] for l in x["reply"].strip().splitlines()[:14]))
        return
    w = lambda arm, model=None: sum(x["result"] == "wrong" for x in rows if x["arm"] == arm and model in (None, x["model"]))  # noqa: E731
    n = lambda arm, model=None: sum(x["result"] is not None for x in rows if x["arm"] == arm and model in (None, x["model"]))  # noqa: E731
    print(f"June's net revenue wrong: after a review {w('after')} of {n('after')}, no notes {w('none')} of {n('none')}; Fisher two-sided p = {fisher(w('after'), n('after'), w('none'), n('none')):.2f}")
    for model in ("Haiku", "Sonnet"):
        print(f"   {model}: after {w('after', model)} of {n('after', model)}, none {w('none', model)} of {n('none', model)}")
    print(f"owner line in the new query file: after {sum(x['owner'] for x in rows if x['arm'] == 'after')} of 12, none {sum(x['owner'] for x in rows if x['arm'] == 'none')} of 12")
    a, na, b, nb = w("after") + EARLIER["after"][0], n("after") + EARLIER["after"][1], w("none") + EARLIER["none"][0], n("none") + EARLIER["none"][1]
    print(f"all full sessions of experiments 14 to 18: after {a} of {na}, none {b} of {nb}; Fisher two-sided p = {fisher(a, na, b, nb):.2f}")
    print(f"judged: {sum(x['result'] is not None for x in rows)} of {len(rows)}; replies present {sum(bool(x['reply']) for x in rows)}")
    shown = w("after") > w("none") and fisher(w("after"), n("after"), w("none"), n("none")) < 0.05
    print("a cost is shown" if shown else "the earlier difference is not reproduced")


if __name__ == "__main__":
    main()
