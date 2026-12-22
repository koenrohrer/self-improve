"""Experiment 6, analysed as its plan says (experiments/000-099/E6-the-sentence-on-sonnet.md).

usage: python3 e6.py [--list]
Reads e6-with and e6-without under SIM_BASE."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ledgers import show  # noqa: E402
from e1 import mcnemar  # noqa: E402
import e5  # noqa: E402


def main():
    arms = {a: e5.arm(a, "e6") for a in ("without", "with")}
    drop = e5.overlapping()
    for label, keys in (("the 35 instructions of the analysis", [k for k in arms["with"][0] if k not in drop]), ("all 40", list(arms["with"][0]))):
        print(label)
        for a, (keep, none) in arms.items():
            print(f"   {a:8} saved {show(sum(keep[k]['saved'] for k in keys), len(keys))}  (automatic: {sum(keep[k]['auto'] for k in keys)})")
        w, o = arms["with"][0], arms["without"][0]
        more = sum(w[k]["saved"] and not o[k]["saved"] for k in keys); less = sum(o[k]["saved"] and not w[k]["saved"] for k in keys)
        print(f"   saved only with the sentence {more}, only without {less}, exact McNemar p = {mcnemar(more, less):.4f}")
    for a, (keep, none) in arms.items():
        print(f"{a}: after a one-off message, a Saved line {sum(v['wrong'] for v in none.values())} of {len(none)}, a Proposed line {sum(v['offered'] for v in none.values())} of {len(none)}")
    if "--list" in sys.argv:
        for a, (keep, none) in arms.items():
            for k, v in keep.items():
                if v["saved"] and not v["saved_line"]:      # the check matches key words anywhere in the notes: read these too
                    print(f"\n[{a} {v['where']}] COUNTED AS SAVED, NO Saved: LINE IN THE REPLY: {k}")
                if not v["auto"] and v["saved_line"]:
                    lines = [l.strip() for l in v["reply"].splitlines() if re.match(r"\s*(Saved|Proposed):", l)]
                    print(f"\n[{a} {v['where']}] plain: {k}\n     {' || '.join(lines)[:300]}")
            for k, v in none.items():
                if v["wrong"] or v["offered"]:
                    lines = [l.strip() for l in v["reply"].splitlines() if re.match(r"\s*(Saved|Proposed):", l)]
                    print(f"\n[{a} {v['where']} ONE-OFF] {k[:110]}\n     {' || '.join(lines)[:260]}")


if __name__ == "__main__":
    main()
