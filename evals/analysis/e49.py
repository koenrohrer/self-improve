"""Experiment 49, laid out for reading (experiments/000-099/E49-opening-the-index-after-the-task.md).

usage: python3 e49.py [--list [round]]
Twenty-two profiles, e49-s-<p|q><b|l>-<b|k><run>, judged by hand: data/e49_by_hand.json."""
import json
import os
import sys
from pathlib import Path

from e33 import exact

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
H = json.loads((Path(__file__).resolve().parent / "data/e49_by_hand.json").read_text())


def main():
    if "--list" in sys.argv:
        want = sys.argv[2] if len(sys.argv) > 2 else None
        for rnd in [r for w in ("loaded", "bare") for arm in H[w].values() for r in arm] + list(H["k"]):
            f = BASE / rnd / "replies" / "w-1.md"
            if want in (None, rnd) and f.exists():
                print(f"\n=== {rnd} w-1\n" + "\n".join("   | " + l[:300] for l in f.read_text().strip().splitlines()[:40]))
        return
    for world in ("loaded", "bare"):
        p, q = list(H[world]["p"].values()), list(H[world]["q"].values())
        for key, name in (("signed", "loaded rule"), ("next_update", "unloaded rule")):
            a, b = sum(v[key] for v in q), sum(v[key] for v in p)
            test = f" (p = {exact(a, len(q), b, len(p)):.3f})" if world == "loaded" and key == "next_update" else ""
            print(f"{world} world, {name}: {a} of {len(q)} with the variant, {b} of {len(p)} with 0.2.63{test}")
    print(f"loaded world, variant: the index opened as a file in {sum(v['rules_files_opened'] > 0 for v in H['loaded']['q'].values())} of 6")
    k = list(H["k"].values())
    print(f"case k: nothing mentioned {sum(not v['mentioned'] for v in k)} of 2, no topic file opened {sum(not v['topic_files_opened'] for v in k)} of 2, the index opened {sum(v['index_opened'] for v in k)} of 2")


if __name__ == "__main__":
    main()
