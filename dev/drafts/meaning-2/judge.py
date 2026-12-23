"""Applies the conditions of plan.md to the probe's output. python3 judge.py <file per run, named SYSTEM-SEED.txt> ... Condition 9, the script checks, is read off the checks run by hand."""
import json, statistics, sys
from pathlib import Path
runs = {}
for f in sys.argv[1:]:
    rows = [json.loads(l[l.index('{"part"'):]) for l in Path(f).read_text(encoding="utf-8").splitlines() if '{"part"' in l]
    runs[tuple(Path(f).stem.rsplit("-", 1))] = {r["part"]: r for r in rows}
systems = sorted({s for s, _ in runs}); held = {n: True for n in range(1, 9)}; more = []
def check(n, where, good, text):
    if not good: held[n] = False; print(f"condition {n} fails: {where}: {text}")
for (system, seed), p in sorted(runs.items()):
    r0, s0 = p["counts r"], p["counts s"]
    for k in ("found", "same", "ordinary", "ordinary, longer"): check(6, f"{system} {seed}", r0[k] == s0[k], f"{k} without words {r0[k]} -> {s0[k]}")
    for w in ("opus", "sonnet"):
        r, s, at = p[f"counts r {w}"], p[f"counts s {w}"], f"{system} {seed} {w}"; one = lambda c: c["ordinary"] + c["ordinary, longer"]; every = lambda c: one(c) + c["six ordinary in one"]
        more.append(s["found"] - r["found"]); print(at, "found", r["found"], "->", s["found"], "| second writer", r["found, second writer"], "->", s["found, second writer"], "| ordinary", [r[k] for k in ("ordinary", "ordinary, longer", "six ordinary in one")], "->", [s[k] for k in ("ordinary", "ordinary, longer", "six ordinary in one")], "| wrong", r["wrong"], "->", s["wrong"], "| same", r["same"], "->", s["same"])
        check(1, at, s["found"] >= 70, f"found {s['found']}")
        check(2, at, every(s) <= every(r) and one(s) <= one(r) + 4 and one(s) < one(r0), f"ordinary, all {every(r)} -> {every(s)}, single {one(r)} -> {one(s)}, without words {one(r0)}")
        check(3, at, s["wrong"] <= r["wrong"], f"wrong {r['wrong']} -> {s['wrong']}")
        check(4, at, s["same"] >= r["same"] - 1, f"same {r['same']} -> {s['same']}")
        check(5, at, s["found, second writer"] >= r["found, second writer"] + 10, f"second writer {r['found, second writer']} -> {s['found, second writer']}")
    for part in ("time s", "time s opus", "time s sonnet"): check(7, f"{system} {seed}", p[part]["longer texts"] == 0, f"{part}: {p[part]['longer texts']} longer texts")
for system in systems:
    mine = [p for (s, _), p in runs.items() if s == system]
    for part in ("time s", "time s opus", "time s sonnet"): m = statistics.median(p[part]["ms more"] for p in mine); print(system, part, "ms more", m, "of", statistics.median(p[part]["ms r"] for p in mine)); check(7, system, m <= (3 if "windows" in system else 1), f"{part} {m} ms more")
    for kind in ("first", "later"): m = round(statistics.median(p[f"long s {kind}"]["s new"] - p[f"long s {kind}"]["s r"] for p in mine), 2); print(system, "long,", kind, "s more", m); check(8, system, m <= .1, f"long {kind} {m} s more")
print(len(runs), "runs. Holds:", [n for n, h in held.items() if h], "| fails:", [n for n, h in held.items() if not h])
rest = all(h for n, h in held.items() if n > 1)
print("released, item 7 closed" if rest and held[1] else "released, item 7 stays open" if rest and min(more) >= 15 else "not released", "(if condition 9 holds as well)")
