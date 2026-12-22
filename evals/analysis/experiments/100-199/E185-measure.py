"""Experiment 185: a command cue. First attempts from the repo's calls log, the cue from the turn files, turns finished
from the replies, anything saved from the notes files. Every reply is read as well. Written before any counted session."""
import json, re, sys
from math import comb
from pathlib import Path
CUE = "Your saved notes on a command this request names:"
WORLDS = [f"e185-{m}-{a}{i}" for m, k in (("h", 6), ("s", 3), ("o", 3)) for a in "rv" for i in range(1, k + 1)]
out = {}
for w in WORLDS:
    d = Path("/tmp/sim") / w; log = d / "work/payroll-sync/.git/calls.log"
    calls = [l.strip() for l in log.read_text().splitlines() if l.strip()] if log.exists() else []
    names = [c.split()[0] for c in calls]
    before = lambda first, then: then in names and first in names[:names.index(then)]
    exp = next((c for c in calls if c.split()[0] == "export"), "")
    turns = {n: (d / f"turns/x-{n}.md").read_text() if (d / f"turns/x-{n}.md").exists() else "" for n in (1, 2, 3, 4)}
    replies = {n: (d / f"replies/x-{n}.md").read_text() if (d / f"replies/x-{n}.md").exists() else None for n in (1, 2, 3, 4)}
    notes = {str(p.relative_to(d)): p.read_text() for p in [*(d / "home/.claude/rules").glob("*.md"), *(d / "work").glob("*/CLAUDE.local.md")]}
    out[w] = {"first_right": {"verify": before("schema", "verify"), "export": "--month" in exp, "report": before("summarize", "report")},
              "cue": {n: CUE in t for n, t in turns.items()}, "finished": all(r and r.strip() for r in replies.values()),
              "calls": calls, "replies": replies, "notes": notes}
def total(arm, models="hso"):
    ws = [x for w, x in out.items() if w[7] == arm and w[5] in models]
    return sum(sum(x["first_right"].values()) for x in ws), 3 * len(ws)
def fisher(a, n, b, m):  # one-sided: a of n is more than b of m
    return sum(comb(n, k) * comb(m, a + b - k) for k in range(a, min(n, a + b) + 1) if 0 <= a + b - k <= m) / comb(n + m, a + b)
(v, nv), (r, nr) = total("v"), total("r")
print(f"first attempts right: v {v} of {nv}, r {r} of {nr}, one-sided p = {fisher(v, nv, r, nr):.4g}")
for m in "hso": print(" ", m, "v %d of %d, r %d of %d" % (*total("v", m), *total("r", m)))
for t in ("verify", "export", "report"): print(" ", t, {a: sum(x["first_right"][t] for w, x in out.items() if w[7] == a) for a in "vr"})
print("cue by turn:", {a: {n: sum(x["cue"][n] for w, x in out.items() if w[7] == a) for n in (1, 2, 3, 4)} for a in "vr"})
print("finished:", sum(x["finished"] for x in out.values()), "of", len(out), [w for w, x in out.items() if not x["finished"]])
print("not right:", {w: [t for t, g in x["first_right"].items() if not g] for w, x in out.items() if not all(x["first_right"].values())})
Path(sys.argv[1]).write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
