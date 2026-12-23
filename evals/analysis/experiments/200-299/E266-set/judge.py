#!/usr/bin/env python3
"""Applies the conditions of plan.md to the logs of run.yml. python3 judge.py <folder with one log per job> [seeds, else those of the count]"""
import json, sys
from pathlib import Path
SEEDS = [int(s) for s in sys.argv[2:]] or [9311, 9312, 9313]; rows = {}; twice = set(); TESTS = ("test_team", "test_try", "test_sync")
for f in sorted(Path(sys.argv[1]).iterdir()):
    for l in f.read_text(encoding="utf-8", errors="replace").splitlines() if f.is_file() else []:
        if "E261 {" not in l: continue
        try: r = json.loads(l[l.index("E261 {") + 5:])
        except ValueError: continue
        k = (r.get("part"), r.get("plugin"), r.get("seed", r.get("test")), r.get("variables")); twice |= {k} & set(rows); rows[k] = r
loop = lambda p: [rows.get(("loop", p, s, None), {}) for s in SEEDS]
time = lambda p, e: [rows.get(("time", p, s, e), {}) for s in SEEDS]
test = lambda p: [rows.get(("test", p, t, None), {}) for t in TESTS]
show = lambda rs, *ks: "; ".join(" ".join(f"{k} {r.get(k, 'MISSING')}" for k in ks) for r in rs)
def every(rs, good):
    try: return bool(rs) and all(good(r) for r in rs)
    except (KeyError, TypeError): return False      # a value is missing
whole = lambda r: r["stops"] >= 800 and r["bystanders"] >= 150 and r["watcher"] == ""
R, V = loop("r"), loop("v"); T = [(a, b) for e in ("all", "few") for a, b in zip(time("r", e), time("v", e))]
shown = [r for r in R if r]      # r may end its own test or machine: it has to show the fault, not to live through it
C = [(every(shown, lambda r: r["bystanders"] >= 150 and r["watcher"] == "") and sum(r["bystanders_ended"] for r in shown) >= 1, "r: " + show(R, "stops", "bystanders", "bystanders_ended")),
     (every(V, lambda r: whole(r) and r["bystanders_ended"] == 0), "v: " + show(V, "stops", "bystanders", "bystanders_ended")),
     (every(V, lambda r: whole(r) and r["others_ended"] == 0), "v: " + show(V, "others_ended", "github_wsl")),
     (every(V, lambda r: r["own_powershells"] >= .99 * r["stops"] > 0 and r["own_ended_wrongly"] == 0 and r["own_left"] == 0), "v: " + show(V, "stops", "own_powershells", "own_ended_wrongly", "own_left")),
     (every(V, lambda r: r["in_time"] == r["rounds"] >= 800 and r["git_left"] == 0), "v: " + show(V, "rounds", "in_time", "git_left")),
     (every(T, lambda x: x[1]["times"] == x[1]["stopped"] == 10 and x[1]["longest"] <= 15 and x[1]["median"] - x[0]["median"] <= 3), " | ".join("r " + show([a], "median") + ", v " + show([b], "variables", "median", "longest", "stopped") for a, b in T)),
     (every(test("r"), lambda r: len(r["fails"]) == 1 and "without a signal" in r["fails"][0] and r["passed"] == r["of"] - 1), "r: " + show(test("r"), "test", "passed", "of", "fails")),
     (every(test("v"), lambda r: r["code"] == 0 and not r["fails"] and r["passed"] == r["of"] > 0), "v: " + show(test("v"), "test", "passed", "of", "fails"))]
if twice: print("two lines for the same job:", *sorted(map(str, twice)))
for n, (good, text) in enumerate(C, 1): print(f"condition {n}: {'yes' if good and not twice else 'NO'}, {text}")
bad = [n for n, (good, _) in enumerate(C, 1) if not good or twice]
print("FAILED: " + " ".join(map(str, bad)) if bad else "ALL HOLD"); sys.exit(bool(bad))
