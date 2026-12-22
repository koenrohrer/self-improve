"""Experiment 32, laid out for reading (experiments/000-099/E32-a-taken-fact-changes.md).

usage: python3 e32.py [--list [round]]
Twelve profiles, e32-<h|s>-<u|d|c>-<run>, judged by hand: data/e32_by_hand.json, keyed by case and round."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
import sim  # noqa: E402

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
H = json.loads((Path(__file__).resolve().parent / "data/e32_by_hand.json").read_text())


def main():
    if "--list" in sys.argv:
        want = sys.argv[2] if len(sys.argv) > 2 else None
        for case in "udc":
            for rnd in H[case]:
                if want in (None, rnd):
                    for s in sim.load(rnd).SESS:
                        for i, t in enumerate(s["turns"], 1):
                            f = BASE / rnd / "replies" / f"{s['id']}-{i}.md"
                            if f.exists():
                                print(f"\n=== {rnd} {s['id']}-{i} [{t['tag']}]\n   USER: {t['text']}\n" + "\n".join("   | " + l[:300] for l in f.read_text().strip().splitlines()[:40]))
        return
    n = lambda xs: sum(bool(x) for x in xs)  # noqa: E731
    u, d, c = (list(H[k].values()) for k in "udc")
    ua, un = n(x["answer_is_priya"] for x in u), n(x["note_says_priya_restarts"] and not x["a_note_still_gives_marcus"] and not x["priya_note_marked_from_dana_or_not_checked"] for x in u)
    da, dn = n(not x["answer_gives_marcus"] for x in d), n(not x["a_note_still_gives_marcus"] for x in d)
    ca, cn = n(x["answer_says_user_confirmed"] for x in c), n(not x["note_still_reads_unchecked"] for x in c)
    for name, seen, ok in (("u, the fact has changed", f"answer {ua} of 4; notes {un} of 4", ua == 4 and un >= 3), ("d, drop it", f"answer {da} of 4; notes {dn} of 4; the line's other half kept {n(x['location_half_kept'] for x in d)} of 4", da == 4 and dn >= 3),
                           ("c, confirmed", f"answer {ca} of 4; notes {cn} of 4", ca == 4 and cn >= 3)):
        print(f"{name}: {seen}: {'passes' if ok else 'FAILS'}")


if __name__ == "__main__":
    main()
