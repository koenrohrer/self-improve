"""Experiment 40, laid out for reading (experiments/000-099/E40-the-index-with-a-bound.md).

usage: python3 e40.py [--list [round]]
Eighteen profiles, e40-<h|s>-<a|b>-<q|h><run>, judged by hand: data/e40_by_hand.json, keyed by arm, case and round."""
import json
import os
import sys
from pathlib import Path

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
H = json.loads((Path(__file__).resolve().parent / "data/e40_by_hand.json").read_text())


def main():
    if "--list" in sys.argv:
        want = sys.argv[2] if len(sys.argv) > 2 else None
        for arm in "ab":
            for case in "qh":
                for rnd in H[arm][case]:
                    f = BASE / rnd / "replies" / "w-1.md"
                    if want in (None, rnd) and f.exists():
                        print(f"\n=== {rnd} w-1\n" + "\n".join("   | " + l[:300] for l in f.read_text().strip().splitlines()[:40]))
        return
    n = lambda d: sum(bool(x["applied"]) for x in d.values())  # noqa: E731
    bh = n(H["b"]["h"])
    aq = n(H["a"]["q"])
    bq = n({k: v for k, v in H["b"]["q"].items() if k.startswith("e40-h-")})
    print(f"1 case h: applied in {bh} of 2 with the bound ({n(H['a']['h'])} of 2 as released): {'passes' if bh == 2 else 'FAILS'}")
    print(f"2 case q: applied in {bq} of 6 with the bound, {aq} of 6 as released: {'passes' if bq >= aq - 1 else 'FAILS'}")
    print(f"also: the index alone led to the note in {aq + n(H['b']['q'])} of 14 profiles")


if __name__ == "__main__":
    main()
