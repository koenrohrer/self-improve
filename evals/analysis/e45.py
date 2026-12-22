"""Experiment 45, laid out for reading (experiments/000-099/E45-opus-as-the-main-session.md).

usage: python3 e45.py [--list [round]]
Fifteen profiles, e45-o-<a|r>-<q|k><run>, judged by hand: data/e45_by_hand.json."""
import json
import os
import sys
from pathlib import Path

from e33 import exact

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
H = json.loads((Path(__file__).resolve().parent / "data/e45_by_hand.json").read_text())


def main():
    if "--list" in sys.argv:
        want = sys.argv[2] if len(sys.argv) > 2 else None
        for rnd in [r for arm in H["q"].values() for r in arm] + list(H["k"]):
            f = BASE / rnd / "replies" / "w-1.md"
            if want in (None, rnd) and f.exists():
                print(f"\n=== {rnd} w-1\n" + "\n".join("   | " + l[:300] for l in f.read_text().strip().splitlines()[:40]))
        return
    a, r = list(H["q"]["a"].values()), list(H["q"]["r"].values())
    aa, ra = sum(v["applied"] for v in a), sum(v["applied"] for v in r)
    am, rm = sum(v["topic_files_opened"] > 3 for v in a), sum(v["topic_files_opened"] > 3 for v in r)
    k = list(H["k"].values())
    print(f"applied: {ra} of 6 with 0.2.62, {aa} of 6 with 0.2.61: Opus applies the rule without the sentence ({aa} of 6, the plan's second case)")
    print(f"more than three topics' files opened: {rm} of 6 with 0.2.62, {am} of 6 with 0.2.61 (p = {exact(am, 6, rm, 6):.3f}, reported, not a condition)")
    print(f"case k: no notes file opened {sum(not v['topic_files_opened'] for v in k)} of 3, nothing mentioned {sum(not v['mentioned'] for v in k)} of 3")


if __name__ == "__main__":
    main()
