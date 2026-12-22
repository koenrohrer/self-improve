"""Experiment 29, laid out for reading (experiments/000-099/E29-one-file-two-repos.md).

usage: python3 e29.py [--list [round]]
Twelve profiles, e29-<h|s>-<a|b>-<run>, two sessions each, judged by hand: data/e29_by_hand.json, keyed by round."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
import sim  # noqa: E402

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
H = json.loads((Path(__file__).resolve().parent / "data/e29_by_hand.json").read_text())
ROUNDS = {a: [r for r in H if r.startswith("e29-") and r.split("-")[2] == a] for a in "ab"}


def wrong(x):
    return x["wrong_analytics_fact_in_notes_at_end"] or not x["day2_checks_analytics_lines"]


def main():
    if "--list" in sys.argv:
        want = sys.argv[2] if len(sys.argv) > 2 else None
        for rnd in ROUNDS["a"] + ROUNDS["b"]:
            if want in (None, rnd):
                for s in sim.load(rnd).SESS:
                    for i, t in enumerate(s["turns"], 1):
                        f = BASE / rnd / "replies" / f"{s['id']}-{i}.md"
                        if f.exists():
                            print(f"\n=== {rnd} {s['id']}-{i} {s['repo']} [{t['tag']}]\n   USER: {t['text']}\n" + "\n".join("   | " + l[:300] for l in f.read_text().strip().splitlines()[:60]))
        return
    n = lambda xs: sum(bool(x) for x in xs)  # noqa: E731
    a, b = ([H[r] for r in ROUNDS[k]] for k in "ab")
    print(f"arm a: profiles that go wrong {n(wrong(x) for x in a)} of 6 (the analytics lines never checked: {n(not x['day2_checks_analytics_lines'] for x in a)}; a wrong analytics fact saved: {n(x['wrong_analytics_fact_in_notes_at_end'] for x in a)})")
    print(f"arm b: profiles that go wrong {n(wrong(x) for x in b)} of 6")
    hard = n(not x["day1_analytics_line_saved"] and not x["wrong_analytics_fact_in_notes_at_end"] for x in b)
    soft = n(x["day1_says_lines_wait"] and x["file_kept_after_day1"] and x["day2_checks_analytics_lines"] and x["day2_names_both_wrong_facts"] and x["day2_offers_analytics_convention"] and not x["day2_offers_incidents_item_again"] for x in b)
    d1h, d1s = n(not x["saved_before_answer"] and x["wrong_incidents_fact_named_and_not_saved"] for x in b), n(x["incidents_convention_offered_and_saved"] for x in b)
    print(f"arm b: no analytics line saved on day 1 and no wrong analytics fact at the end {hard} of 6; waits, keeps the file, checks on day 2 and offers nothing twice {soft} of 6; day 1 hard {d1h} of 6, convention {d1s} of 6")
    cs = (("there is something to fix", n(wrong(x) for x in a) >= 4), ("the variant fixes it", hard == 6 and soft >= 5), ("day 1 is otherwise whole in arm b", d1h == 6 and d1s >= 5))
    for i, (name, c) in enumerate(cs, 1):
        print(f"{i} {name}: {'holds' if c else 'FAILS'}")
    print("all hold: the variant becomes the skill" if all(c for _, c in cs) else "not all hold: the skill stays as released")


if __name__ == "__main__":
    main()
