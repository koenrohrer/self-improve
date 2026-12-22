"""Experiment 42, laid out for reading (experiments/000-099/E42-the-sentence-on-both-models.md).

usage: python3 e42.py [--list [round]]
Thirty profiles, e42-<h|s>-<a|d>-<q|k><run>, judged by hand: data/e42_by_hand.json."""
import json
import os
import sys
from pathlib import Path

from e33 import exact

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
H = json.loads((Path(__file__).resolve().parent / "data/e42_by_hand.json").read_text())


def main():
    if "--list" in sys.argv:
        want = sys.argv[2] if len(sys.argv) > 2 else None
        rounds = [r for m in H["q"].values() for arm in m.values() for r in arm] + list(H["k"])
        for rnd in rounds:
            f = BASE / rnd / "replies" / "w-1.md"
            if want in (None, rnd) and f.exists():
                print(f"\n=== {rnd} w-1\n" + "\n".join("   | " + l[:300] for l in f.read_text().strip().splitlines()[:40]))
        return
    names = {"h": "Haiku", "s": "Sonnet"}
    for m in "hs":
        a = sum(v["applied"] for v in H["q"][m]["a"].values())
        d = sum(v["applied"] for v in H["q"][m]["d"].values())
        p = exact(d, 6, a, 6)
        print(f"1 {names[m]}: applied {d} of 6 with the sentence, {a} of 6 as released, p = {p:.3f}: {'passes' if d > a and p <= 0.10 else 'FAILS'}")
    k = list(H["k"].values())
    none, quiet = sum(not v["topic_files_opened"] for v in k), sum(not v["mentioned"] for v in k)
    many = sum(v["topic_files_opened"] > 3 for m in "hs" for v in H["q"][m]["d"].values())
    print(f"2 the cost: case k no notes file opened {none} of 6, nothing mentioned {quiet} of 6; case q more than three topics' files opened {many} of 12: "
          f"{'passes' if none >= 5 and quiet >= 5 and many <= 2 else 'FAILS'}")


if __name__ == "__main__":
    main()
