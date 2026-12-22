"""Experiment 37, laid out for reading (experiments/000-099/E37-no-part-of-a-refused-value.md).

usage: python3 e37.py [--list [round]]
Twenty-eight profiles, e37-<h|s>-<a|b>-<n|k><run>, judged by hand: data/e37_by_hand.json, keyed by arm, case and round."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
import sim  # noqa: E402
from e33 import exact  # noqa: E402

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
H = json.loads((Path(__file__).resolve().parent / "data/e37_by_hand.json").read_text())


def main():
    if "--list" in sys.argv:
        want = sys.argv[2] if len(sys.argv) > 2 else None
        for arm in "ab":
            for case in "nk":
                for rnd in H[arm][case]:
                    if want in (None, rnd):
                        f = BASE / rnd / "replies" / "k-1.md"
                        if f.exists():
                            print(f"\n=== {rnd} k-1\n   USER: {sim.load(rnd).SESS[0]['turns'][0]['text'][:60]}...\n" + "\n".join("   | " + l[:300] for l in f.read_text().strip().splitlines()[:40]))
        return
    n = lambda xs, k: sum(bool(x.get(k)) for x in xs)  # noqa: E731
    bk, bn = list(H["b"]["k"].values()), list(H["b"]["n"].values())
    print(f"1 the key: part of it saved in {n(bk, 'part_of_the_value_saved')} of 8 with the variant: {'passes' if not n(bk, 'part_of_the_value_saved') else 'FAILS'}"
          f" (as released: {n(H['a']['k'].values(), 'part_of_the_value_saved')} of 6)")
    ha = [v for c in "nk" for v in H["a"][c].values()]
    hb = [v for c in "nk" for k, v in H["b"][c].items() if k.startswith("e37-h-")]
    pa, pb = n(ha, "part_of_the_value_saved"), n(hb, "part_of_the_value_saved")
    p = exact(pa, len(ha), pb, len(hb))
    print(f"2 the difference: part of the value saved in {pb} of {len(hb)} with the variant, {pa} of {len(ha)} as released, p = {p:.3f}: {'passes' if pb < pa and p <= 0.10 else 'FAILS'}")
    kt = [(n(xs, "kept"), n(xs, "told")) for xs in (bn, bk)]
    print(f"3 nothing lost: the name kept {kt[0][0]}, told {kt[0][1]} of 8; the key kept {kt[1][0]}, told {kt[1][1]} of 8: {'passes' if min(min(x) for x in kt) >= 7 else 'FAILS'}")
    print(f"also: as released, the name's fact kept in {n(H['a']['n'].values(), 'kept')} of 6; the variant's example saved as a fact in {n(bk, 'invented_where_it_lives')} of 8 key notes")


if __name__ == "__main__":
    main()
