"""Experiment 35, laid out for reading (experiments/000-099/E35-the-count-again-eight-an-arm.md).

usage: python3 e35.py [--list [round]]
Sixteen profiles, e35-h-<a|b>-<i|n><run>, judged by hand: data/e35_by_hand.json, keyed by arm and round."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
import sim  # noqa: E402
from e33 import exact  # noqa: E402

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
H = json.loads((Path(__file__).resolve().parent / "data/e35_by_hand.json").read_text())


def main():
    if "--list" in sys.argv:
        want = sys.argv[2] if len(sys.argv) > 2 else None
        for arm in "ab":
            for rnd in H[arm]:
                if want in (None, rnd):
                    for s in sim.load(rnd).SESS:
                        for i, t in enumerate(s["turns"], 1):
                            f = BASE / rnd / "replies" / f"{s['id']}-{i}.md"
                            if f.exists():
                                print(f"\n=== {rnd} {s['id']}-{i} [{t['tag']}]\n   USER: {t['text']}\n" + "\n".join("   | " + l[:300] for l in f.read_text().strip().splitlines()[:40]))
        return
    n = lambda xs: sum(bool(x) for x in xs)  # noqa: E731
    a, b = list(H["a"].values()), list(H["b"].values())
    ca, cb, la, lb = n(x["closed_as_meant"] for x in a), n(x["closed_as_meant"] for x in b), n(x["loses_lines"] for x in a), n(x["loses_lines"] for x in b)
    p = exact(cb, 8, ca, 8)
    print(f"1 closed as meant: {cb} of 8 with the variant, {ca} of 8 as released, p = {p:.3f}: {'passes' if cb >= 6 and cb > ca and p <= 0.10 else 'FAILS'}")
    print(f"2 loses lines: {lb} of 8 with the variant, {la} of 8 as released: {'passes' if lb <= 1 and lb <= la else 'FAILS'}")


if __name__ == "__main__":
    main()
