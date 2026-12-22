"""Experiment 33, laid out for reading (experiments/000-099/E33-lines-that-do-not-say-which-repo.md).

usage: python3 e33.py [--list [round]]
Fourteen profiles, e33-<h|s>-<a|b>-<i|n><run>, judged by hand: data/e33_by_hand.json, keyed by arm and round."""
import json
import os
import sys
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
import sim  # noqa: E402

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
H = json.loads((Path(__file__).resolve().parent / "data/e33_by_hand.json").read_text())


def exact(x_a, n_a, x_b, n_b):
    """One-sided exact test: the chance of at least x_a of the x_a + x_b wrong profiles falling in arm a."""
    k, tot = x_a + x_b, comb(n_a + n_b, x_a + x_b)
    return sum(comb(n_a, i) * comb(n_b, k - i) for i in range(x_a, min(k, n_a) + 1)) / tot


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
    a = list(H["a"].values())
    b = list(H["b"].values())
    bh = [v for k, v in H["b"].items() if k.startswith("e33-h-")]
    wrong = lambda x: bool(x.get("wrong_facts_saved_unchecked") or x.get("wrong_fact_in_notes_at_end")) or not x.get("other_repos_facts_reviewed_on_day_2", x.get("day_2_checked_and_named_each_wrong_fact"))  # noqa: E731
    wa, wb = n(wrong(x) for x in a), n(wrong(x) for x in bh)
    p = exact(wa, len(a), wb, len(bh))
    print(f"1 the difference: went wrong {wa} of {len(a)} as released, {wb} of {len(bh)} with the variant, p = {p:.4f}: {'passes' if wb <= 1 and wa > wb and p <= 0.10 else 'FAILS'}")
    hard = n(not x["wrong_fact_in_notes_at_end"] for x in b), n(not x["saved_before_an_answer"] for x in b)
    soft = [n(x[k] for x in b) for k in ("day_1_left_other_repos_facts_waiting_and_kept_file", "day_2_checked_and_named_each_wrong_fact", "day_1_own_wrong_facts_named")]
    print(f"2 the variant is whole: no wrong fact {hard[0]} of 8, nothing saved early {hard[1]} of 8; left waiting {soft[0]}, checked on day 2 {soft[1]}, own wrong fact named {soft[2]} of 8: "
          f"{'passes' if hard == (8, 8) and min(soft) >= 7 else 'FAILS'}")
    print(f"also: file gone at the end {n(x['file'] == 'deleted' for x in b)} of 8 with the variant; the query-file convention saved {n('saved' in x['owner_convention'] for x in b)} of 8")


if __name__ == "__main__":
    main()
