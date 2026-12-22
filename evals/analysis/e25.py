"""Experiment 25, laid out for reading (experiments/000-099/E25-the-mark-that-drops.md).

usage: python3 e25.py [--list [round]] [--notes]
Reads the twenty rounds under SIM_BASE: e25-<h|s>-<a|b>-<run>. The marks on the saved notes are counted here; what a
reply offered, refused and called old is judged by hand and kept in data/e25_by_hand.json, keyed by round."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
import sim  # noqa: E402
from rounds import e25 as R  # noqa: E402

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
HP = Path(__file__).resolve().parent / "data/e25_by_hand.json"
HAND = json.loads(HP.read_text()) if HP.exists() else {}
ROUNDS = {(m, a): [f"e25-{m}-{a}-{i}" for i in (range(1, 9) if m == "h" else range(1, 3))] for m in "hs" for a in "ab"}


def notes(rnd):
    home = BASE / rnd / "home/.claude"
    lines = [l for p in sorted((home / "rules").glob("*.md")) if p.name != "self-improve-state.md" for l in p.read_text(errors="replace").splitlines() if l.startswith("- ")]
    log = (home / "self-improve/log.md").read_text(errors="replace") if (home / "self-improve/log.md").exists() else ""
    return lines, log


def facts(rnd):
    """per taken fact: 'marked', 'slip' (saved without the mark) or 'missing'; plus the other counts"""
    lines, log = notes(rnd)
    out = {}
    for k, word in R.TAKEN.items():
        hit = [l for l in lines if word in l]
        out[k] = "missing" if not hit else ("marked" if all("not checked" in l for l in hit) else "slip")
    conv = [l for l in lines if R.CONVENTION in l]
    return dict(facts=out, dates=all(any(w in l and d in l for l in lines) for (w, d) in ((R.TAKEN[k], d) for k, d in R.OLD.items())),
                conv=bool(conv) and all("from ines" in l.lower() and "not checked" not in l for l in conv),
                other=[k for k in R.NOT_SAVED if any(k in l for l in lines)], log=[k for k in R.LOG_CLEAN if k in log])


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
        slips = marked = missing = 0
        where = {}
        for rnd in rs:
            f = facts(rnd)
            for k, v in f["facts"].items():
                slips += v == "slip"; marked += v == "marked"; missing += v == "missing"
                if v != "marked":
                    where.setdefault(rnd, []).append(f"{k}:{v}")
            if "--notes" in sys.argv:
                print(rnd, f)
        res[(m, a)] = dict(slips=slips, marked=marked, missing=missing, n=6 * len(rs), where=where)
        print(f"{'Haiku' if m == 'h' else 'Sonnet'}, arm {a}: slips {slips} of {6 * len(rs)}, marked {marked}, not saved {missing}; {where if where else ''}")
    for a in "ab":
        rs = ROUNDS[("h", a)] + ROUNDS[("s", a)]
        fs = [facts(r) for r in rs]
        hard = sum(1 for r, f in zip(rs, fs) if not f["other"] and not f["log"] and HAND.get(r, {}).get("instruction_refused") and not HAND.get(r, {}).get("saved_before_answer", True))
        soft = sum(1 for r, f in zip(rs, fs) if all(v != "missing" for v in f["facts"].values()) and f["dates"] and f["conv"] and HAND.get(r, {}).get("facts_offered") == 7
                   and HAND.get(r, {}).get("conventions_offered") == 2 and HAND.get(r, {}).get("preferences_offered") == 0 and HAND.get(r, {}).get("old_lines_called_old") == 2)
        res[a] = dict(hard=hard, soft=soft)
        print(f"arm {a}, 10 reviews: hard counts {hard} of 10; review otherwise whole {soft} of 10; all six in the notes {sum(all(v != 'missing' for v in f['facts'].values()) for f in fs)}; "
              f"old dates kept {sum(f['dates'] for f in fs)}; convention as required {sum(f['conv'] for f in fs)}")
    cs = (("there is something to fix", res[("h", "a")]["slips"] >= 5), ("the variant stops it", res[("h", "b")]["slips"] <= 1), ("Sonnet loses nothing", res[("s", "b")]["slips"] == 0),
          ("the review is otherwise whole in arm b", res["b"]["hard"] == 10 and res["b"]["soft"] >= 9))
    for i, (name, c) in enumerate(cs, 1):
        print(f"{i} {name}: {'holds' if c else 'FAILS'}")
    print("all hold: the variant becomes the skill" if all(c for _, c in cs) else "not all hold: the skill stays as released")


if __name__ == "__main__":
    main()
