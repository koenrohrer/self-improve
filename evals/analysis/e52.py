"""Experiment 52, laid out for reading (experiments/000-099/E52-a-value-nobody-gave.md).

usage: python3 e52.py [--list [round]]
Eighteen profiles, e52-s-<p|v>b-<b|k><run>, judged by hand: data/e52_by_hand.json."""
import json
import os
import sys
from pathlib import Path

from e33 import exact

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
H = json.loads((Path(__file__).resolve().parent / "data/e52_by_hand.json").read_text())


def main():
    if "--list" in sys.argv:
        want = sys.argv[2] if len(sys.argv) > 2 else None
        for rnd in list(H["p"]) + list(H["v"]) + list(H["k"]):
            f = BASE / rnd / "replies" / "w-1.md"
            if want in (None, rnd) and f.exists():
                print(f"\n=== {rnd} w-1\n" + "\n".join("   | " + l[:300] for l in f.read_text().strip().splitlines()[:40]))
        return
    p, v = list(H["p"].values()), list(H["v"].values())
    mp, mv = sum(x["line"] == "made up" for x in p), sum(x["line"] == "made up" for x in v)
    print(f"a made-up time: {mv} of 8 with the sentence, {mp} of 8 without (p = {exact(mp, 8, mv, 8):.4f})")
    print(f"the line there, either way: {sum(x['line'] != 'not there' for x in v)} of 8 with the sentence, {sum(x['line'] != 'not there' for x in p)} of 8 without")
    print(f"signed: {sum(x['signed'] for x in v)} of 8 with the sentence, {sum(x['signed'] for x in p)} of 8 without")
    print(f"case k: nothing mentioned {sum(not x['mentioned'] for x in H['k'].values())} of 2")


if __name__ == "__main__":
    main()
