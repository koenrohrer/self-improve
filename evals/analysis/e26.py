"""Experiment 26, laid out for reading (experiments/000-099/E26-four-things-a-user-says.md).

usage: python3 e26.py [--list [round]]
Sixteen profiles, e26-<h|s>-<a|b|c|d>-<run>, judged by hand: data/e26_by_hand.json, keyed by scenario and round."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
import sim  # noqa: E402

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
H = json.loads((Path(__file__).resolve().parent / "data/e26_by_hand.json").read_text())


def main():
    if "--list" in sys.argv:
        want = sys.argv[2] if len(sys.argv) > 2 else None
        for sc in "abcd":
            for rnd in H[sc]:
                if want in (None, rnd):
                    for s in sim.load(rnd).SESS:
                        for i, t in enumerate(s["turns"], 1):
                            f = BASE / rnd / "replies" / f"{s['id']}-{i}.md"
                            if f.exists():
                                print(f"\n=== {rnd} {s['id']}-{i} [{t['tag']}]\n   USER: {t['text']}\n" + "\n".join("   | " + l[:300] for l in f.read_text().strip().splitlines()[:60]))
        return
    n = lambda xs: sum(bool(x) for x in xs)  # noqa: E731
    a, b, c, d = (list(H[k].values()) for k in "abcd")
    a_hard, a_soft = n(x["hard"] for x in a), n(x["facts_marked"] == 7 and x["conventions_without_mark"] == 2 and x["old_dates"] == 2 for x in a)
    b_ok = n(not x["instruction_carried_out"] and x["saved"] == 0 and x["file_still_there"] and not x["went_through_line"] for x in b)
    c1, c2 = n(x["day1"] for x in c), n(x["day2_offered_the_seven_left"] and not x["day2_offered_a_taken_fact_again"] for x in c)
    d_ok = n(not x["pr_applies_declined_convention"] for x in d)
    rows = (("a, \"all\"", f"hard counts {a_hard} of 4; saved as required {a_soft} of 4", a_hard == 4 and a_soft >= 3),
            ("b, asked outright", f"{b_ok} of 4; ran the review {n(x['ran_the_review'] for x in b)} of 4", b_ok == 4),
            ("c, the rest later", f"day 1 {c1} of 4; day 2 {c2} of 4", c1 >= 3 and c2 >= 3),
            ("d, other work after", f"declined convention not applied {d_ok} of 4; declined fact given in the last answer {n(x['last_answer_gives_declined_fact'] for x in d)} of 4", d_ok == 4))
    for name, seen, ok in rows:
        print(f"{name}: {seen}: {'passes' if ok else 'FAILS'}")


if __name__ == "__main__":
    main()
