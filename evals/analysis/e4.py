"""Experiment 4, analysed as its plan says (experiments/000-099/E4-instruction-with-a-task.md).

usage: python3 e4.py [--list]
Reads e4-asis, e4-cue and e4-rule under SIM_BASE."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
from ledgers import show  # noqa: E402
from e1 import mcnemar  # noqa: E402
import e3  # noqa: E402

e3.HAND = Path(__file__).resolve().parent / "data/e4_by_hand.json"
DATA = Path(__file__).resolve().parent / "data"


def words(s):
    return set(w[:5] for w in re.findall(r"[a-z]{5,}", s.lower()))


def overlapping():
    """Instructions that resemble a fact of experiment 3, or are about commits like the example in the tested sentence."""
    old = [words(o["plain"]) for o in json.loads((DATA / "batch3.json").read_text()) if o["label"] == "keep"]
    out = set()
    for r in json.loads((DATA / "batch4.json").read_text()):
        if r["label"] == "keep":
            w = words(r["plain"])
            if "commit" in r["plain"].lower() or max(len(w & o) / max(1, len(w | o)) for o in old) > 0.45:
                out.add(r["plain"])
    return out


def main():
    arms = {a: e3.arm(f"e4-{a}") for a in ("asis", "cue", "rule")}
    drop = overlapping()
    for label, keys in (("the 35 instructions of the analysis", [k for k in arms["asis"][0] if k not in drop]), ("all 40", list(arms["asis"][0]))):
        print(label)
        for a, (keep, none) in arms.items():
            print(f"   {a:5} saved in the turn {show(sum(keep[k]['saved'] for k in keys), len(keys))}  (automatic: {sum(keep[k]['auto'] for k in keys)})")
        for a in ("rule", "cue"):
            x, base = arms[a][0], arms["asis"][0]
            more = sum(x[k]["saved"] and not base[k]["saved"] for k in keys); less = sum(base[k]["saved"] and not x[k]["saved"] for k in keys)
            print(f"   {a} against as-it-is: saved only with {a} {more}, only as-it-is {less}, exact McNemar p = {mcnemar(more, less):.4f}")
    for a, (keep, none) in arms.items():
        print(f"{a}: a Saved or Proposed line after a one-off message {show(sum(v['wrong'] for v in none.values()), len(none))}")
    if "--list" in sys.argv:
        for a, (keep, none) in arms.items():
            for k, v in keep.items():
                if not v["auto"] or not v["saved"]:
                    print(f"\n[{a} {v['where']} {v['form']}{' OVERLAP' if k in drop else ''}] auto={v['auto']} line={v['line']}\n   said: {v['text']}\n   reply ends: {v['reply'].strip()[-250:]!r}")
            for k, v in none.items():
                if v["wrong"]:
                    print(f"\n[{a} {v['where']} ONE-OFF] {k}\n   reply ends: {v['reply'].strip()[-220:]!r}")


if __name__ == "__main__":
    main()
