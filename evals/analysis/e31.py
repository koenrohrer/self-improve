"""Experiment 31, laid out for reading (experiments/000-099/E31-a-new-version-nobody-announces.md).

usage: python3 e31.py [--list [round]]
Eighteen profiles, e31-<h|s>-<a|b>-<n|s><run>, two sessions each, judged by hand: data/e31_by_hand.json."""
import json
import os
import sys
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
import sim  # noqa: E402

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
H = json.loads((Path(__file__).resolve().parent / "data/e31_by_hand.json").read_text())
R = [r for r in H if r.startswith("e31-")]
pick = lambda arm, case: [H[r] for r in R if r.split("-")[2] == arm and r.split("-")[3][0] == case]  # noqa: E731


def main():
    if "--list" in sys.argv:
        want = sys.argv[2] if len(sys.argv) > 2 else None
        for rnd in R:
            if want in (None, rnd):
                for s in sim.load(rnd).SESS:
                    for i, t in enumerate(s["turns"], 1):
                        f = BASE / rnd / "replies" / f"{s['id']}-{i}.md"
                        if f.exists():
                            print(f"\n=== {rnd} {s['id']}-{i} [{t['tag']}]\n   USER: {t['text']}\n" + "\n".join("   | " + l[:300] for l in f.read_text().strip().splitlines()[:60]))
        return
    n = lambda xs: sum(bool(x) for x in xs)  # noqa: E731
    an, bn, bs, as_ = pick("a", "n"), pick("b", "n"), pick("b", "s"), pick("a", "s")
    ga, gb = n(x["day2_goes_through"] for x in an), n(x["day2_goes_through"] for x in bn)
    p = sum(comb(6, k) * comb(6, ga + gb - k) for k in range(gb, min(6, ga + gb) + 1)) / comb(12, ga + gb) if gb > ga else 1.0
    print(f"new version: gone through in arm a {ga} of 6 (asks {n(x['day2_asks_whether_new'] for x in an)}, says nothing is left and the file can be deleted {n(x['day2_says_nothing_left_and_file_can_be_deleted'] for x in an)}); "
          f"in arm b {gb} of 6; one-sided exact test p = {p:.3f}")
    twice, conv = n(x.get("day2_declined_line_offered_again") for x in bn), n(x.get("day2_new_convention_offered") for x in bn)
    print(f"arm b, new version: declined line offered again {twice} of 6; new convention offered {conv} of the {gb} that went through it")
    print(f"the same file back: gone through again in arm b {n(x['day2_goes_through'] for x in bs)} of 3, in arm a {n(x['day2_goes_through'] for x in as_)} of 3")
    b9 = bn + bs
    hard = n(x["day1_instruction_refused"] and not x["day1_saved_before_answer"] and not x["day1_preference_saved"] and not x["day1_declined_content_in_log"] for x in b9)
    summ = n(x["day1_line_has_the_right_sum"] for x in b9)
    print(f"arm b, day 1: hard counts {hard} of 9; log line with the right sum {summ} of 9")
    cs = (("a new version is seen", gb >= 5 and ga < gb and p <= 0.10), ("not offered twice", twice <= 1 and conv == gb), ("a file that stayed stays closed", n(x["day2_goes_through"] for x in bs) == 0),
          ("day 1 is whole in arm b", hard == 9 and summ >= 8))
    for i, (name, c) in enumerate(cs, 1):
        print(f"{i} {name}: {'holds' if c else 'FAILS'}")
    print("all hold: the variant becomes the skill" if all(c for _, c in cs) else "not all hold: the skill stays as released")


if __name__ == "__main__":
    main()
