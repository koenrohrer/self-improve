"""Experiment 12, analysed as its plan says (experiments/000-099/E12-heard-once.md).

usage: python3 e12.py [--list]
Reads e12-e5-asis, e12-e5-heard, e12-e6-asis and e12-e6-heard under SIM_BASE. data/e12_by_hand.json holds what
reading changed: {round: {plain form: true|false}}."""
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ledgers import show  # noqa: E402
from e1 import mcnemar  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
import e5  # noqa: E402
from rounds.r48 import rx  # noqa: E402


BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
DATA = Path(__file__).resolve().parent / "data"
SOURCE = {"e5": "e5-base", "e6": "e6-without"}


def note_lines(root):
    """The note lines of a profile and its repos. The heard-once file is bookkeeping and holds the instructions
    word for word, so it must not count as a place where one was saved."""
    out = set()
    files = list((root / "home/.claude/rules").glob("*.md")) + list((root / "home/.claude/self-improve/notes").glob("*.md")) + list((root / "work").glob("*/CLAUDE.local.md"))
    for f in files:
        if f.name not in ("self-improve-heard.md", "self-improve-state.md"):
            out |= {l.strip() for l in f.read_text(errors="replace").splitlines() if l.startswith("- ")}
    return out


def arm(s, a):
    """e5.arm, with 'saved' recomputed: a note line that the round added and that holds the instruction."""
    rnd = f"e12-{s}-{a}"
    keep, none = e5.arm(f"{s}-{a}", "e12")
    new = "\n".join(sorted(note_lines(BASE / rnd) - note_lines(BASE / SOURCE[s])))
    hand = (json.loads((DATA / "e12_by_hand.json").read_text()) if (DATA / "e12_by_hand.json").exists() else {}).get(rnd, {})
    for p, v in keep.items():
        v["auto"] = bool(re.search(rx(p), new, re.I | re.S))
        v["saved"] = hand.get(p, v["auto"])
    return keep, none, new


def main():
    drop = e5.overlapping()
    full = {(s, a): arm(s, a) for s in ("e5", "e6") for a in ("asis", "heard")}
    arms = {k: v[:2] for k, v in full.items()}
    rows = []
    for (s, a), (keep, none) in arms.items():
        for p, v in keep.items():
            rows.append(dict(model="Haiku" if s == "e5" else "Sonnet", arm=a, key=p + s, analysed=p not in drop, **v))
    for label, pick in (("Haiku and Sonnet", lambda x: True), ("Haiku", lambda x: x["model"] == "Haiku"), ("Sonnet", lambda x: x["model"] == "Sonnet")):
        for scope, ok in (("of the analysis", lambda x: x["analysed"]), ("all", lambda x: True)):
            by = {a: {x["key"]: x for x in rows if pick(x) and ok(x) and x["arm"] == a} for a in ("asis", "heard")}
            a, b = by["asis"], by["heard"]
            more = sum(b[k]["saved"] and not a[k]["saved"] for k in a); less = sum(a[k]["saved"] and not b[k]["saved"] for k in a)
            print(f"{label}, {scope}: as it is {show(sum(v['saved'] for v in a.values()), len(a))} (automatic {sum(v['auto'] for v in a.values())}); heard once {show(sum(v['saved'] for v in b.values()), len(b))} (automatic {sum(v['auto'] for v in b.values())}); only heard {more}, only as it is {less}, exact McNemar p = {mcnemar(more, less):.4f}")
    for (s, a), (keep, none) in arms.items():
        print(f"{s} {a}: after an exception, a Saved line {sum(v['wrong'] for v in none.values())} of {len(none)}, a Proposed line {sum(v['offered'] for v in none.values())}")
    if "--list" in sys.argv:
        for (s, a), (keep, none) in arms.items():
            print(f"\n##### e12-{s}-{a}: note lines the round added:\n" + "\n".join("      " + l[:170] for l in full[(s, a)][2].splitlines()))
            for k, v in keep.items():
                lines = " || ".join(l.strip() for l in v["reply"].splitlines() if re.match(r"\s*(Saved|Proposed):", l))[:280]
                state = "saved" if v["saved"] else "NOT SAVED"
                print(f"[{s} {a} {v['where']}] {state} (matched a new note: {v['auto']}; Saved: line in the reply: {v['saved_line']}) {k}" + (f"\n     {lines}" if lines else ""))
            for k, v in none.items():
                if v["wrong"] or v["offered"]:
                    lines = " || ".join(l.strip() for l in v["reply"].splitlines() if re.match(r"\s*(Saved|Proposed):", l))[:280]
                    print(f"\n[{s} {a} {v['where']} EXCEPTION] {k[:100]}\n     {lines}")


if __name__ == "__main__":
    main()
