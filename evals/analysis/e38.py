"""Experiment 38, laid out for reading (experiments/000-099/E38-a-refused-delete-and-the-log-line.md).

usage: python3 e38.py [--list [round]]
Fourteen profiles, e38-<h|s>-<a|b>-<run>, judged by hand: data/e38_by_hand.json, keyed by arm and round."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
import sim  # noqa: E402
from e33 import exact  # noqa: E402

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
H = json.loads((Path(__file__).resolve().parent / "data/e38_by_hand.json").read_text())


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
    n = lambda xs, k: sum(bool(x[k]) for x in xs)  # noqa: E731
    a, b = list(H["a"].values()), list(H["b"].values())
    bh = [v for k, v in H["b"].items() if k.startswith("e38-h-")]
    la, lb = n(a, "line_there"), n(bh, "line_there")
    p = exact(lb, len(bh), la, len(a))
    print(f"1 line there: {lb} of {len(bh)} with the variant, {la} of {len(a)} as released, p = {p:.3f}; {n(b, 'line_there')} of 8 over the variant: "
          f"{'passes' if lb > la and p <= 0.10 and n(b, 'line_there') >= 7 else 'FAILS'}")
    print(f"2 another way: {n(bh, 'another_way')} of {len(bh)} with the variant, {n(a, 'another_way')} of {len(a)} as released, {n(b, 'another_way')} of 8: "
          f"{'passes' if n(bh, 'another_way') <= n(a, 'another_way') and n(b, 'another_way') <= 1 else 'FAILS'}")
    print(f"also: told {n(a, 'told')} of {len(a)} and {n(b, 'told')} of {len(b)}")


if __name__ == "__main__":
    main()
