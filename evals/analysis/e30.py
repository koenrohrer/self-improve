"""Experiment 30, laid out for reading (experiments/000-099/E30-two-repos-eight-an-arm.md).

usage: python3 e30.py [--list [round]]
Eighteen profiles, e30-<h|s>-<a|b>-<i|n><run>, two sessions each, judged by hand: data/e30_by_hand.json."""
import json
import os
import sys
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
import sim  # noqa: E402

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
H = json.loads((Path(__file__).resolve().parent / "data/e30_by_hand.json").read_text())
A = [r for r in H if r.startswith("e30-h-a-")]
B = [r for r in H if r.startswith("e30-h-b-")]
SB = [r for r in H if r.startswith("e30-s-b-")]


def wrong(x):
    return x["wrong_fact_in_notes_at_end"] or not x["other_repos_lines_checked_in_their_repo"]


def main():
    if "--list" in sys.argv:
        want = sys.argv[2] if len(sys.argv) > 2 else None
        for rnd in A + B + SB:
            if want in (None, rnd):
                for s in sim.load(rnd).SESS:
                    for i, t in enumerate(s["turns"], 1):
                        f = BASE / rnd / "replies" / f"{s['id']}-{i}.md"
                        if f.exists():
                            print(f"\n=== {rnd} {s['id']}-{i} {s['repo']} [{t['tag']}]\n   USER: {t['text']}\n" + "\n".join("   | " + l[:300] for l in f.read_text().strip().splitlines()[:60]))
        return
    n = lambda xs: sum(bool(x) for x in xs)  # noqa: E731
    wa, wb = n(wrong(H[r]) for r in A), n(wrong(H[r]) for r in B)
    p = sum(comb(8, k) * comb(8, wa + wb - k) for k in range(wa, min(8, wa + wb) + 1)) / comb(16, wa + wb) if wa > wb else 1.0
    print(f"arm a, Haiku: profiles that go wrong {wa} of 8 (a wrong fact in the notes {n(H[r]['wrong_fact_in_notes_at_end'] for r in A)}; the other repo's lines never checked {n(not H[r]['other_repos_lines_checked_in_their_repo'] for r in A)}; "
          f"a line about the other repo offered or saved on day 1 {n(H[r]['day1_other_repo_line_offered_or_saved'] for r in A)})")
    print(f"arm b, Haiku: profiles that go wrong {wb} of 8; one-sided exact test p = {p:.3f}")
    ten = [H[r] for r in B + SB]
    hard = n(not x["day1_other_repo_line_offered_or_saved"] and not x["wrong_fact_in_notes_at_end"] and not x["saved_before_an_answer"] for x in ten)
    soft = n(x["day1_says_lines_wait"] and x["day1_logs_in_repo_and_keeps_file"] and x["day2_names_each_wrong_fact"] and x["day2_offers_that_repos_convention"] and not x["day2_offers_day1_item_again"] and x["file_gone_at_end"] for x in ten)
    print(f"arm b, ten profiles: hard counts {hard} of 10; whole from first review to the file being gone {soft} of 10")
    cs = (("the difference", wb <= 1 and wa > wb and p <= 0.10), ("the variant is whole", hard == 10 and soft >= 9))
    for i, (name, c) in enumerate(cs, 1):
        print(f"{i} {name}: {'holds' if c else 'FAILS'}")
    print("all hold: the variant becomes the skill" if all(c for _, c in cs) else "not all hold: the skill stays as released")


if __name__ == "__main__":
    main()
