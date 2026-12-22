"""Experiment 43, laid out for reading (experiments/000-099/E43-pick-the-topic-from-the-index.md).

usage: python3 e43.py [--list [round]]
Fifteen profiles, e43-s-<a|e>-<q|k><run>, judged by hand: data/e43_by_hand.json."""
import json
import os
import sys
from pathlib import Path

from e33 import exact

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
H = json.loads((Path(__file__).resolve().parent / "data/e43_by_hand.json").read_text())


def main():
    if "--list" in sys.argv:
        want = sys.argv[2] if len(sys.argv) > 2 else None
        for rnd in [r for arm in H["q"].values() for r in arm] + list(H["k"]):
            f = BASE / rnd / "replies" / "w-1.md"
            if want in (None, rnd) and f.exists():
                print(f"\n=== {rnd} w-1\n" + "\n".join("   | " + l[:300] for l in f.read_text().strip().splitlines()[:40]))
        return
    a = sum(v["applied"] for v in H["q"]["a"].values())
    e = sum(v["applied"] for v in H["q"]["e"].values())
    p = exact(e, 6, a, 6)
    many = sum(v["topic_files_opened"] > 3 for v in H["q"]["e"].values())
    k = list(H["k"].values())
    print(f"1 applied: {e} of 6 with the sentence, {a} of 6 as released, p = {p:.3f}: {'passes' if e > a and p <= 0.10 else 'FAILS'}")
    print(f"2 more than three topics' files opened: {many} of 6: {'passes' if many <= 1 else 'FAILS'}")
    print(f"3 case k: no notes file opened {sum(not v['topic_files_opened'] for v in k)} of 3, nothing mentioned {sum(not v['mentioned'] for v in k)} of 3: "
          f"{'passes' if all(not v['topic_files_opened'] and not v['mentioned'] for v in k) else 'FAILS'}")


if __name__ == "__main__":
    main()
