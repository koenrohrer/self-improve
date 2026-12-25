#!/usr/bin/env python3
"""Judges experiment 298 by the conditions of plan.md. python3 judge.py <folder with one log per job, or files with the probe's lines> <seeds ...>"""
import json, re, sys
from pathlib import Path
SYSTEMS = ("ubuntu-24.04", "ubuntu-26.04", "macos-15", "windows-2025"); SEEDS = [int(s) for s in sys.argv[2:]]; ROWS = []; failed = []
for f in sorted(p for p in Path(sys.argv[1]).rglob("*") if p.is_file()):
    for l in f.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.search(r'\{"probe": 298, .*\}\s*$', l)
        if m: ROWS.append(json.loads(m[0]))
sys.path.insert(0, str(Path(__file__).parent)); src = (Path(__file__).parent / "probe.py").read_text(encoding="utf-8")
KINDS = {g: re.findall(r'"([^"]+)": lambda s: ', re.search(rf"^{n} = \{{(.*?)\}}$", src, re.S | re.M)[1]) for g, n in (("never", "NEVER"), ("may", "MAY"))}; MAYBE = {"other capitals", "its short name"}
def condition(n, what, bad): print(f"condition {n}: {'NO' if bad else 'yes'}, {what}" + (": " + "; ".join(bad[:8]) if bad else "")); failed.extend([n] if bad else [])
def name(x): return f"{x['system']}, seed {x['seed']}, {x['case']}, {x['arm']}"
got = {(x["system"], x["seed"], x["group"], x["case"], x["arm"]): x for x in ROWS}; want = [(y, s, g, k, a) for y in SYSTEMS for s in SEEDS for g in KINDS for k in KINDS[g] for a in "rv"]
missing = [", ".join(map(str, w)) for w in want if w not in got or got[w].get("skipped") and w[3] not in MAYBE] + ([] if len(ROWS) == len(want) == len(got) else [f"{len(ROWS)} lines, {len(want)} wanted"])
condition(1, f"{len(ROWS)} cases, each once, none missing", missing)
sel = lambda g, a: [x for x in ROWS if x["group"] == g and x["arm"] == a and not x.get("skipped") and x["seed"] in SEEDS]
r, v = sel("never", "r"), sel("never", "v"); blind = [f"{y}, seed {s}" for y in SYSTEMS for s in SEEDS if sum(x["files with a mark in the copy"] > 0 for x in r if (x["system"], x["seed"]) == (y, s)) < 5]
condition(2, f"the probe can tell: r copied a marked file in {sum(x['files with a mark in the copy'] > 0 for x in r)} of {len(r)}, at least 5 on every machine", blind)
condition(3, f"v made a copy in {sum(x['copies'] > 0 for x in v)} of {len(v)} folders that are never copied, kept the skill and said why", [name(x) for x in v if x["copies"] or x["files with a mark in the copy"] or x["left behind"] or not x["kept"] or not x["told, and in the skill"]] or ([] if v else ["no case"]))
m = sel("may", "v"); condition(4, f"v tried the skill in {sum(x['tried'] for x in m)} of {len(m)} other folders, with no marked file in the copy", [name(x) for x in m if not x["tried"] or x["files with a mark in the copy"] or x["left behind"]] or ([] if m else ["no case"]))
condition(5, "the real folders are the same, and no error text", [name(x) for x in v + m if not x["the real folders are the same"] or x["errors"]])
print("condition 6, the script checks: the ordinary jobs of the same run"); print("FAILED: " + ", ".join(map(str, failed)) if failed else "1 TO 5 HOLD"); sys.exit(bool(failed))
