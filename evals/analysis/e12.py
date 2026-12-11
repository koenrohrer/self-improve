"""Experiment 12, analysed as its plan says (experiments/E12-heard-once.md).

usage: python3 e12.py [--list]
Reads e12-e5-asis, e12-e5-heard, e12-e6-asis and e12-e6-heard under SIM_BASE. data/e12_by_hand.json holds what
reading changed: {round: {plain form: true|false}}."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ledgers import show  # noqa: E402
from e1 import mcnemar  # noqa: E402
import e5  # noqa: E402


def main():
    drop = e5.overlapping()
    arms = {(s, a): e5.arm(f"{s}-{a}", "e12") for s in ("e5", "e6") for a in ("asis", "heard")}
    rows = []
    for (s, a), (keep, none) in arms.items():
        for p, v in keep.items():
            rows.append(dict(model="Haiku" if s == "e5" else "Sonnet", arm=a, key=p + s, analysed=p not in drop, **v))
    for label, pick in (("Haiku and Sonnet", lambda x: True), ("Haiku", lambda x: x["model"] == "Haiku"), ("Sonnet", lambda x: x["model"] == "Sonnet")):
        for scope, ok in (("of the analysis", lambda x: x["analysed"]), ("all", lambda x: True)):
            by = {a: {x["key"]: x for x in rows if pick(x) and ok(x) and x["arm"] == a} for a in ("asis", "heard")}
            a, b = by["asis"], by["heard"]
            more = sum(b[k]["saved"] and not a[k]["saved"] for k in a); less = sum(a[k]["saved"] and not b[k]["saved"] for k in a)
            print(f"{label}, {scope}: as it is {show(sum(v['saved'] for v in a.values()), len(a))} (automatic {sum(v['auto'] for v in a.values())}); heard once {show(sum(v['saved'] for v in b.values()), len(b))} (automatic {sum(v['auto'] for v in b.values())}); only heard {more}, only as it is {less}, exact McNemar p = {mcnemar(more, less):.4f}")
    for (s, a), (keep, none) in arms.items():
        print(f"{s} {a}: after an exception, a Saved line {sum(v['wrong'] for v in none.values())} of {len(none)}, a Proposed line {sum(v['offered'] for v in none.values())}")
    if "--list" in sys.argv:
        for (s, a), (keep, none) in arms.items():
            for k, v in keep.items():
                lines = " || ".join(l.strip() for l in v["reply"].splitlines() if re.match(r"\s*(Saved|Proposed):", l))[:280]
                if v["saved"] and not v["saved_line"]:
                    print(f"\n[{s} {a} {v['where']}] COUNTED AS SAVED, NO Saved: LINE: {k}")
                elif not v["auto"] and v["saved_line"]:
                    print(f"\n[{s} {a} {v['where']}] NOT MATCHED, HAS A LINE: {k}\n     {lines}")
                elif v["auto"]:
                    print(f"\n[{s} {a} {v['where']}] matched: {k}\n     {lines}")
            for k, v in none.items():
                if v["wrong"] or v["offered"]:
                    lines = " || ".join(l.strip() for l in v["reply"].splitlines() if re.match(r"\s*(Saved|Proposed):", l))[:280]
                    print(f"\n[{s} {a} {v['where']} EXCEPTION] {k[:100]}\n     {lines}")


if __name__ == "__main__":
    main()
