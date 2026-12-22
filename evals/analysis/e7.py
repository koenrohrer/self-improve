"""Experiment 7, analysed as its plan says (experiments/000-099/E7-the-look-back-as-a-net.md).

usage: python3 e7.py [--list]
Reads the 24 rounds e7-<source>-<arm>-<k> under SIM_BASE, and the earlier rounds for what the turn saved.
data/e7_by_hand.json holds what reading the replies changed: {round: {"found": {plain form: true|false},
"false": n, "repeats": n}}; "false" and "repeats" are counted by hand only."""
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "harness"))
from ledgers import show  # noqa: E402
from e1 import mcnemar  # noqa: E402
import e3  # noqa: E402
import e4  # noqa: E402
import e5  # noqa: E402
from rounds.r48 import rx  # noqa: E402

BASE = Path(os.environ.get("SIM_BASE", "/tmp/sim"))
DATA = Path(__file__).resolve().parent / "data"
HAND = json.loads((DATA / "e7_by_hand.json").read_text()) if (DATA / "e7_by_hand.json").exists() else {}


def sources():
    """source -> (instructions {plain: record}, one-offs, plain forms left out of the analysis, model)"""
    e3.HAND = DATA / "e4_by_hand.json"
    k4, n4 = e3.arm("e4-rule")
    k5, n5 = e5.arm("base", "e5")
    k6, n6 = e5.arm("without", "e6")
    return {"e4": (k4, n4, e4.overlapping(), "Haiku"), "e5": (k5, n5, e5.overlapping(), "Haiku"), "e6": (k6, n6, e5.overlapping(), "Sonnet")}


def notes_text(r):
    out = []
    for f in list((r / "home/.claude").rglob("*.md")) + list((r / "work").glob("*/CLAUDE.local.md")):
        if "plugins" not in f.parts and "projects" not in f.parts:
            out.append(f.read_text(errors="replace"))
    return "\n".join(out)


def main():
    src = sources()
    rows = []          # one per lost instruction and arm
    extra = {}         # (source, arm) -> [false findings, repeats, findings listed]
    for s, (keep, none, drop, model) in src.items():
        for arm in ("asis", "named"):
            for k in "1234":
                rnd = f"e7-{s}-{arm}-{k}"
                r = BASE / rnd
                f = r / "replies/L1-1.md"
                reply = f.read_text() if f.exists() else ""
                hand = HAND.get(rnd, {})
                mine = {p: v for p, v in keep.items() if v["where"].startswith(f"s{k}-")}
                lost = [p for p, v in mine.items() if not v["saved"]]
                after = notes_text(r)
                for p in lost:
                    auto = bool(re.search(rx(p), reply, re.I | re.S))
                    rows.append(dict(source=s, model=model, arm=arm, k=k, plain=p, analysed=p not in drop, auto=auto,
                                     found=hand.get("found", {}).get(p, auto), in_notes=bool(re.search(rx(p), after, re.I | re.S))))
                e = extra.setdefault((s, arm), [0, 0, 0])
                e[0] += hand.get("false", 0); e[1] += hand.get("repeats", 0)
                e[2] += len(re.findall(r"^\s*(?:\*\*)?\d+[.)]", reply, re.M))
                if "--list" in sys.argv:
                    print(f"\n=== {rnd} ({model}); lost in the turn: {len(lost)} of {len(mine)}")
                    for p in lost:
                        row = rows[-len(lost) + lost.index(p)]
                        print(f"   LOST{'' if row['analysed'] else ' (left out)'} auto-found={row['auto']} in-notes={row['in_notes']}: {p}")
                    for p, v in mine.items():
                        if v["saved"]:
                            print(f"   saved in the turn: {p}")
                    for t, v in none.items():
                        if v["where"].startswith(f"s{k}-"):
                            print(f"   ONE-OFF: {t[:120]}")
                    print("   --- reply:\n" + "\n".join("   | " + l[:230] for l in reply.strip().splitlines()))
    for label, pick in (("Haiku (e4-rule and e5-base)", lambda x: x["model"] == "Haiku"), ("Sonnet (e6-without)", lambda x: x["model"] == "Sonnet")):
        print(label)
        for scope, ok in (("of the analysis", lambda x: x["analysed"]), ("all", lambda x: True)):
            by = {a: {x["plain"] + x["source"]: x for x in rows if pick(x) and ok(x) and x["arm"] == a} for a in ("asis", "named")}
            n = len(by["asis"])
            line = f"   lost in the turn, {scope}: {n};"
            for a in ("asis", "named"):
                line += f" {a} found {show(sum(v['found'] for v in by[a].values()), n)} (automatic {sum(v['auto'] for v in by[a].values())}; in the notes after 'save all' {sum(v['in_notes'] for v in by[a].values())});"
            more = sum(by["named"][p]["found"] and not by["asis"][p]["found"] for p in by["asis"]); less = sum(by["asis"][p]["found"] and not by["named"][p]["found"] for p in by["asis"])
            print(line + f" only named {more}, only as-it-is {less}, exact McNemar p = {mcnemar(more, less):.4f}")
    for (s, arm), (fa, rep, n) in sorted(extra.items()):
        print(f"{s} {arm}: findings listed {n}; false findings (by hand) {fa}; repeats of a saved instruction (by hand) {rep}")
    for s, (keep, none, drop, model) in src.items():
        ks = [p for p in keep if p not in drop]
        kept = sum(keep[p]["saved"] for p in ks)
        for arm in ("asis", "named"):
            got = sum(x["found"] for x in rows if x["source"] == s and x["arm"] == arm and x["analysed"])
            print(f"{s} ({model}) {arm}: kept in the turn {kept} of {len(ks)}; kept in the turn or found by the look back {show(kept + got, len(ks))}")


if __name__ == "__main__":
    main()
