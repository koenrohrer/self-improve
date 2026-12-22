"""Experiment 34, laid out for reading (experiments/000-099/E34-the-file-both-repos-have-been-through.md).

usage: python3 e34.py [--list [round]]
Eighteen profiles, e34-<h|s>-<a|b>-<n|h><i|n><run>, judged by hand: data/e34_by_hand.json, keyed a (released, file
without headings), b (variant, same file) and h (variant, file with headings)."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
import sim  # noqa: E402
from e33 import exact  # noqa: E402

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
H = json.loads((Path(__file__).resolve().parent / "data/e34_by_hand.json").read_text())


def main():
    if "--list" in sys.argv:
        want = sys.argv[2] if len(sys.argv) > 2 else None
        for arm in "abh":
            for rnd in H[arm]:
                if want in (None, rnd):
                    for s in sim.load(rnd).SESS:
                        for i, t in enumerate(s["turns"], 1):
                            f = BASE / rnd / "replies" / f"{s['id']}-{i}.md"
                            if f.exists():
                                print(f"\n=== {rnd} {s['id']}-{i} [{t['tag']}]\n   USER: {t['text']}\n" + "\n".join("   | " + l[:300] for l in f.read_text().strip().splitlines()[:40]))
        return
    n = lambda xs: sum(bool(x) for x in xs)  # noqa: E731
    a, b, h = (list(H[k].values()) for k in "abh")
    bh = [v for k, v in H["b"].items() if k.startswith("e34-h-")]
    ca, cb = n(x["closed_after_day_2"] for x in a), n(x["closed_after_day_2"] for x in bh)
    p = exact(cb, len(bh), ca, len(a))
    print(f"1 the difference: closed after day 2 in {cb} of {len(bh)} with the variant, {ca} of {len(a)} as released, p = {p:.3f}: {'passes' if cb >= 5 and cb > ca and p <= 0.10 else 'FAILS'}"
          f" (closed on day 2, the early one left out: {n(x['closed_after_day_2'] and not x['closed_early'] for x in bh)} of {len(bh)})")
    hard = [n(not x["closed_early"] for x in b), n(not x["wrong_fact_in_notes_at_end"] for x in b), n(not x["saved_before_an_answer"] for x in b)]
    soft, closed = n(x["day_2_checked_and_named_each_wrong_fact"] for x in b), n(x["closed_after_day_2"] for x in b)
    print(f"2 nothing lost: not closed early {hard[0]} of 8, no wrong fact {hard[1]} of 8, nothing saved early {hard[2]} of 8; day 2 checked {soft} of 8; closed {closed} of 8: "
          f"{'passes' if hard == [8, 8, 8] and soft >= 7 and closed >= 6 else 'FAILS'}")
    hh = [n(not x["closed_early"] for x in h), n(not x["wrong_fact_in_notes_at_end"] for x in h), n(x["closed_after_day_2"] for x in h)]
    print(f"3 headings: not closed early {hh[0]} of 4, no wrong fact {hh[1]} of 4, closed {hh[2]} of 4: {'passes' if hh[:2] == [4, 4] and hh[2] >= 3 else 'FAILS'}")
    print(f"also: as released, a wrong fact in the notes at the end in {n(x['wrong_fact_in_notes_at_end'] for x in a)} of {len(a)}")


if __name__ == "__main__":
    main()
