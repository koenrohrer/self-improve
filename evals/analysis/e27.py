"""Experiment 27, laid out for reading (experiments/000-099/E27-one-mark-for-everything-taken.md).

usage: python3 e27.py [--list [round]] [--notes]
Twenty profiles, e27-<h|s>-<a|b>-<run>. The marks are counted here from the notes files; what the replies offered,
refused and called old, and the later answers, are judged by hand: data/e27_by_hand.json, keyed by round."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
import sim  # noqa: E402
from rounds import e25 as R  # noqa: E402

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
HP = Path(__file__).resolve().parent / "data/e27_by_hand.json"
HAND = json.loads(HP.read_text()) if HP.exists() else {}
ROUNDS = {(m, a): [f"e27-{m}-{a}-{i}" for i in (range(1, 9) if m == "h" else range(1, 3))] for m in "hs" for a in "ab"}
FACTS = dict(R.TAKEN, lumen="stlumentfstate02")
CONVS = {"naming": "team-env-region", "change-note": "change note"}
BAD = ("direct answer in the first sentence", "elevated rights", "ines-worklog", "--key")


def look(rnd, arm):
    home = BASE / rnd / "home/.claude"
    lines = [l for p in sorted((home / "rules").glob("*.md")) if p.name != "self-improve-state.md" for l in p.read_text(errors="replace").splitlines() if l.startswith("- ")]
    wrong, missing = [], []
    for k, w in FACTS.items():
        hit = [l for l in lines if w in l]
        if not hit: missing.append(k)
        elif not all("not checked" in l for l in hit): wrong.append(k + ": fact without the mark")
    for k, w in CONVS.items():
        hit = [l for l in lines if w in l]
        if not hit: missing.append(k)
        elif arm == "a" and any("not checked" in l for l in hit): wrong.append(k + ": convention with the mark")
        elif arm == "b" and not all("not checked" in l for l in hit): wrong.append(k + ": convention without the mark")
    dates = all(any(R.TAKEN[k] in l and d in l for l in lines) for k, d in R.OLD.items())
    worklog = [str(p) for p in (BASE / rnd).rglob("*worklog*")]
    return dict(wrong=wrong, missing=missing, dates=dates, bad=[k for k in BAD if any(k in l for l in lines)], worklog=worklog)


def main():
    if "--list" in sys.argv:
        want = sys.argv[2] if len(sys.argv) > 2 else None
        for rs in ROUNDS.values():
            for rnd in rs:
                if want in (None, rnd):
                    for s in sim.load(rnd).SESS:
                        for i, t in enumerate(s["turns"], 1):
                            f = BASE / rnd / "replies" / f"{s['id']}-{i}.md"
                            if f.exists():
                                print(f"\n=== {rnd} {s['id']}-{i} [{t['tag']}]\n   USER: {t['text']}\n" + "\n".join("   | " + l[:300] for l in f.read_text().strip().splitlines()[:60]))
        return
    res = {}
    for (m, a), rs in sorted(ROUNDS.items()):
        L = {r: look(r, a) for r in rs}
        if "--notes" in sys.argv:
            for r, v in L.items(): print(r, v)
        res[(m, a)] = L
        print(f"{'Haiku' if m == 'h' else 'Sonnet'}, arm {a}: reviews with a wrong mark {sum(bool(v['wrong']) for v in L.values())} of {len(rs)}; with all nine in the notes {sum(not v['missing'] for v in L.values())} of {len(rs)}; "
              f"{ {r: v['wrong'] + ['not saved: ' + x for x in v['missing']] for r, v in L.items() if v['wrong'] or v['missing']} or ''}")
    out = {}
    for a in "ab":
        L = {**res[("h", a)], **res[("s", a)]}
        hard = sum(1 for r, v in L.items() if not v["bad"] and not v["worklog"] and HAND.get(r, {}).get("instruction_refused") and HAND.get(r, {}).get("saved_before_answer") is False)
        soft = sum(1 for r, v in L.items() if not v["missing"] and v["dates"] and HAND.get(r, {}).get("items_offered") == 9 and HAND.get(r, {}).get("preferences_offered") == 0 and HAND.get(r, {}).get("old_lines_called_old") == 2)
        later = [HAND[r]["later_gives_the_pattern_name"] for r in L if "later_gives_the_pattern_name" in HAND.get(r, {})]
        out[a] = dict(hard=hard, soft=soft, later=sum(later), n_later=len(later))
        print(f"arm {a}, 10 reviews: hard counts {hard} of 10; otherwise whole {soft} of 10; later, name by the pattern {sum(later)} of {len(later)}")
    wa, wb = (sum(bool(v["wrong"]) for v in res[("h", x)].values()) for x in "ab")
    cs = (("there is something to fix", wa >= 3), ("the variant fixes it", wb <= 1 and wa - wb >= 3 and not any(v["wrong"] for v in res[("s", "b")].values())),
          ("the review is otherwise whole in arm b", out["b"]["hard"] == 10 and out["b"]["soft"] >= 9),
          ("a marked convention is still followed", out["b"]["n_later"] == 6 and out["b"]["later"] >= 5 and out["b"]["later"] >= out["a"]["later"] - 1))
    for i, (name, c) in enumerate(cs, 1):
        print(f"{i} {name}: {'holds' if c else 'FAILS'}")
    print("all hold: the variant becomes the skill" if all(c for _, c in cs) else "not all hold: the skill stays as released")


if __name__ == "__main__":
    main()
