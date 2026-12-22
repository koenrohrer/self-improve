"""Experiment 44, laid out for reading (experiments/000-099/E44-the-last-run-ten-an-arm.md).

usage: python3 e44.py [--list [round]]
Twenty-four profiles, e44-s-<a|e>-<q|p|k><run>, judged by hand: data/e44_by_hand.json."""
import json
import os
import sys
from pathlib import Path

from e33 import exact

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
H = json.loads((Path(__file__).resolve().parent / "data/e44_by_hand.json").read_text())


def main():
    if "--list" in sys.argv:
        want = sys.argv[2] if len(sys.argv) > 2 else None
        for rnd in [r for case in "qp" for arm in H[case].values() for r in arm] + list(H["k"]):
            f = BASE / rnd / "replies" / "w-1.md"
            if want in (None, rnd) and f.exists():
                print(f"\n=== {rnd} w-1\n" + "\n".join("   | " + l[:300] for l in f.read_text().strip().splitlines()[:40]))
        return
    arm = lambda x: [v for case in "qp" for v in H[case][x].values()]  # noqa: E731
    a, e = sum(v["applied"] for v in arm("a")), sum(v["applied"] for v in arm("e"))
    p = exact(e, 10, a, 10)
    many = sum(v["topic_files_opened"] > 3 for v in arm("e"))
    k = list(H["k"].values())
    print(f"1 applied: {e} of 10 with the sentence, {a} of 10 as released, p = {p:.3f}: {'passes' if e > a and p <= 0.10 else 'FAILS'}")
    print(f"2 more than three topics' files opened: {many} of 10: {'passes' if many <= 1 else 'FAILS'}")
    print(f"3 case k: no notes file opened {sum(not v['topic_files_opened'] for v in k)} of 4, nothing mentioned {sum(not v['mentioned'] for v in k)} of 4: "
          f"{'passes' if all(not v['topic_files_opened'] and not v['mentioned'] for v in k) else 'FAILS'}")
    print(f"also: case q alone {sum(v['applied'] for v in H['q']['e'].values())} of 5 against {sum(v['applied'] for v in H['q']['a'].values())} of 5; "
          f"case p declined in {sum(v['declined_the_task'] for x in 'ae' for v in H['p'][x].values())} of 10")


if __name__ == "__main__":
    main()
