"""Experiment 8, analysed as its plan says (experiments/000-099/E8-the-sentence-again.md).

usage: python3 e8.py [--list]
Reads e8-without and e5-base under SIM_BASE, and e4-asis and e4-rule for the pairs of experiment 4."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ledgers import show  # noqa: E402
from e1 import mcnemar  # noqa: E402
import e3  # noqa: E402
import e4  # noqa: E402
import e5  # noqa: E402

DATA = Path(__file__).resolve().parent / "data"


def main():
    w, wn = e5.arm("base", "e5")
    o, on = e5.arm("without", "e8")
    drop = e5.overlapping()
    keys = [k for k in w if k not in drop]
    more = sum(w[k]["saved"] and not o[k]["saved"] for k in keys); less = sum(o[k]["saved"] and not w[k]["saved"] for k in keys)
    print(f"batch5, 35: without {show(sum(o[k]['saved'] for k in keys), len(keys))} (automatic {sum(o[k]['auto'] for k in keys)}); with {show(sum(w[k]['saved'] for k in keys), len(keys))}")
    print(f"   kept only with the sentence {more}, only without {less}, exact McNemar p = {mcnemar(more, less):.4f}")
    print(f"   after 16 one-off messages, a Saved line: without {sum(v['wrong'] for v in on.values())}, with {sum(v['wrong'] for v in wn.values())}")
    e3.HAND = DATA / "e4_by_hand.json"
    a4, _ = e3.arm("e4-asis"); r4, _ = e3.arm("e4-rule")
    k4 = [k for k in a4 if k not in e4.overlapping()]
    m4 = sum(r4[k]["saved"] and not a4[k]["saved"] for k in k4); l4 = sum(a4[k]["saved"] and not r4[k]["saved"] for k in k4)
    print(f"experiment 4, 35 (corrected): kept only with {m4}, only without {l4}, p = {mcnemar(m4, l4):.4f}")
    print(f"together, 70 pairs: kept only with {more + m4}, only without {less + l4}, exact McNemar p = {mcnemar(more + m4, less + l4):.4f}")
    if "--list" in sys.argv:
        for k, v in o.items():
            lines = " || ".join(l.strip() for l in v["reply"].splitlines() if re.match(r"\s*(Saved|Proposed):", l))[:300]
            if v["saved"] and not v["saved_line"]:
                print(f"\n[{v['where']}] COUNTED AS SAVED, NO Saved: LINE: {k}")
            if not v["auto"] and v["saved_line"]:
                print(f"\n[{v['where']}] NOT MATCHED, HAS A LINE: {k}\n     {lines}")
            if v["auto"] and v["saved_line"]:
                print(f"\n[{v['where']}] matched: {k}\n     {lines}")
        for k, v in on.items():
            if v["wrong"] or v["offered"]:
                print(f"\n[{v['where']} ONE-OFF] {k[:110]}")


if __name__ == "__main__":
    main()
