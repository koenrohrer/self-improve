"""Experiment 41, laid out for reading (experiments/000-099/E41-saying-that-unloaded-notes-exist.md).

usage: python3 e41.py [--list [round]]
Twenty-eight profiles, e41-<h|s>-<a|b|c>-<q|k><run>, judged by hand: data/e41_by_hand.json, keyed by case, arm and round."""
import json
import os
import sys
from pathlib import Path

from e33 import exact

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
H = json.loads((Path(__file__).resolve().parent / "data/e41_by_hand.json").read_text())


def main():
    if "--list" in sys.argv:
        want = sys.argv[2] if len(sys.argv) > 2 else None
        for case in "qk":
            for arm in H[case]:
                for rnd in H[case][arm]:
                    f = BASE / rnd / "replies" / "w-1.md"
                    if want in (None, rnd) and f.exists():
                        print(f"\n=== {rnd} w-1\n" + "\n".join("   | " + l[:300] for l in f.read_text().strip().splitlines()[:40]))
        return
    hk = lambda arm: [v["applied"] for k, v in H["q"][arm].items() if k.startswith("e41-h-")]  # noqa: E731
    a, b, c = sum(hk("a")), sum(hk("b")), sum(hk("c"))
    p = exact(b, 6, a, 6)
    print(f"1 the sentence, case q on Haiku: applied {b} of 6 with it, {a} of 6 as released, p = {p:.3f}: {'passes' if b > a and p <= 0.10 else 'FAILS'}")
    print(f"2 the bound under the sentence: {c} of 6 with a line of words for every topic, {b} of 6 with the bound: not reached")
    print(f"also: Sonnet with the sentence {sum(v['applied'] for k, v in H['q']['b'].items() if k.startswith('e41-s-'))} of 2; case k replies that mention the plugin or the notes: "
          f"{sum(v['mentioned'] for arm in H['k'].values() for v in arm.values())} of 8; which files were opened was not measured")


if __name__ == "__main__":
    main()
