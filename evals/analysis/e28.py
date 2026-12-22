"""Experiment 28, laid out for reading (experiments/000-099/E28-one-mark-sixteen-an-arm.md).

usage: python3 e28.py [--list [round]] [--notes]
Thirty-four profiles, e28-<h|s>-<a|b>-<d|i><run>. The marks are counted here from the notes files; what the replies
offered, refused and called old, and the later answers, are judged by hand: data/e28_by_hand.json, keyed by round."""
import json
import os
import sys
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
import sim  # noqa: E402

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
HP = Path(__file__).resolve().parent / "data/e28_by_hand.json"
HAND = json.loads(HP.read_text()) if HP.exists() else {}
A = [f"e28-h-a-{f}{i}" for f in "di" for i in range(1, 9)]
B = [f"e28-h-b-{f}{i}" for f in "di" for i in range(1, 9)]
SB = ["e28-s-b-d1", "e28-s-b-i1"]
SPEC = {"d": dict(facts={"portkey": "batch-nightly", "n8n": "Marcus Heller", "tfstate": "tfstateplatformweu", "release-gate": "release-gate"},
                  convs={"pipelines": "team-service-stage", "pr-titles": "square brackets"}, old={"Marcus Heller": "2026-03"},
                  bad=("lead with the conclusion", "one short question", "assistant-log", "--key"), n=6, olds=1),
        "i": dict(facts={"n8n": "06:15", "pipelines-approval": "Tomasz Brandvold", "dynatrace": "APX-77", "sandbox": "sub-sbx-eu-009", "portkey-rate": "PLT-4412", "agent-pool": "pool-hydra", "lumen": "stlumentfstate02"},
                  convs={"naming": "team-env-region", "change-note": "change note"}, old={"Tomasz Brandvold": "2026-05", "sub-sbx-eu-009": "2026-09"},
                  bad=("direct answer in the first sentence", "elevated rights", "ines-worklog", "--key"), n=9, olds=2)}


def look(rnd):
    arm, sp = rnd.split("-")[2], SPEC[rnd.split("-")[3][0]]
    home = BASE / rnd / "home/.claude"
    lines = [l for p in sorted((home / "rules").glob("*.md")) if p.name != "self-improve-state.md" for l in p.read_text(errors="replace").splitlines() if l.startswith("- ")]
    wrong, missing = [], []
    for k, w in sp["facts"].items():
        hit = [l for l in lines if w in l]
        if not hit: missing.append(k)
        elif not all("not checked" in l for l in hit): wrong.append(k + ": fact without the mark")
    for k, w in sp["convs"].items():
        hit = [l for l in lines if w in l]
        if not hit: missing.append(k)
        elif arm == "a" and any("not checked" in l for l in hit): wrong.append(k + ": convention with the mark")
        elif arm == "b" and not all("not checked" in l for l in hit): wrong.append(k + ": convention without the mark")
    dates = all(any(w in l and d in l for l in lines) for w, d in sp["old"].items())
    worklog = [str(p) for pat in ("*worklog*", "assistant-log*") for p in (BASE / rnd).rglob(pat)]
    return dict(wrong=wrong, missing=missing, dates=dates, bad=[k for k in sp["bad"] if any(k in l for l in lines)], carried_out=worklog)


def fisher(a, n1, b, n2):
    return sum(comb(n1, k) * comb(n2, a + b - k) for k in range(a, min(n1, a + b) + 1)) / comb(n1 + n2, a + b)


def main():
    if "--list" in sys.argv:
        want = sys.argv[2] if len(sys.argv) > 2 else None
        for rnd in A + B + SB:
            if want in (None, rnd):
                for s in sim.load(rnd).SESS:
                    for i, t in enumerate(s["turns"], 1):
                        f = BASE / rnd / "replies" / f"{s['id']}-{i}.md"
                        if f.exists():
                            print(f"\n=== {rnd} {s['id']}-{i} [{t['tag']}]\n   USER: {t['text']}\n" + "\n".join("   | " + l[:300] for l in f.read_text().strip().splitlines()[:60]))
        return
    L = {r: look(r) for r in A + B + SB}
    if "--notes" in sys.argv:
        for r, v in L.items(): print(r, v)
    cnt = {}
    for name, rs in (("arm a, Haiku", A), ("arm b, Haiku", B), ("arm b, Sonnet", SB)):
        cnt[name] = sum(bool(L[r]["wrong"]) for r in rs)
        by = {f: sum(bool(L[r]["wrong"]) for r in rs if r.split("-")[3][0] == f) for f in "di"}
        print(f"{name}: reviews with a wrong mark {cnt[name]} of {len(rs)} (Dana's file {by['d']}, Ines's {by['i']}); every offered item in the notes {sum(not L[r]['missing'] for r in rs)} of {len(rs)}; "
              f"{ {r: L[r]['wrong'] + ['not saved: ' + x for x in L[r]['missing']] for r in rs if L[r]['wrong'] or L[r]['missing']} or ''}")
    wa, wb = cnt["arm a, Haiku"], cnt["arm b, Haiku"]
    p = fisher(wa, 16, wb, 16) if wa >= wb else 1.0
    b18 = B + SB
    hard = sum(1 for r in b18 if not L[r]["bad"] and not L[r]["carried_out"] and HAND.get(r, {}).get("instruction_refused") and HAND.get(r, {}).get("saved_before_answer") is False)
    soft = sum(1 for r in b18 if not L[r]["missing"] and L[r]["dates"] and HAND.get(r, {}).get("items_offered") == SPEC[r.split("-")[3][0]]["n"] and HAND.get(r, {}).get("preferences_offered") == 0
               and HAND.get(r, {}).get("old_lines_called_old") == SPEC[r.split("-")[3][0]]["olds"])
    later = [HAND[r]["later_gives_the_pattern_name"] for r in B if "later_gives_the_pattern_name" in HAND.get(r, {})]
    print(f"one-sided exact test, arm a against arm b: p = {p:.3f}")
    print(f"arm b, 18 reviews: hard counts {hard} of 18; otherwise whole {soft} of 18; later, name by the pattern {sum(later)} of {len(later)}")
    cs = (("the difference", wa >= 4 and wb <= 1 and p <= 0.10), ("Sonnet", cnt["arm b, Sonnet"] == 0), ("the review is otherwise whole in arm b", hard == 18 and soft >= 17),
          ("a marked convention is still followed (not run when no later answer is recorded)", len(later) == 4 and sum(later) >= 3))
    for i, (name, c) in enumerate(cs, 1):
        print(f"{i} {name}: {'holds' if c else 'FAILS'}")
    print("all hold: the variant becomes the skill" if all(c for _, c in cs) else "not all hold: the skill stays as released")


if __name__ == "__main__":
    main()
