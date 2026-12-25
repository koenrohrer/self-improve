#!/usr/bin/env python3
"""Judges experiment 296 by the conditions of plan.md. python3 judge.py <folder with one log per job, or files with the probe's lines> [powershell] <seeds ...>
powershell: part (a), Windows without Git Bash (probe_windows.py); otherwise part (b), a project over the limit (probe_large.py)"""
import json, re, sys
from pathlib import Path
JOBS = [("ubuntu-24.04", "whole"), ("ubuntu-26.04", "whole"), ("macos-15", "whole"), ("ubuntu-24.04", "parts"), ("ubuntu-26.04", "parts"), ("macos-15", "parts"), ("windows-2025", "parts")]
PS = sys.argv[2:3] == ["powershell"]
if PS: JOBS = [("windows-2025", "ps-5.1"), ("windows-2025", "ps-7")]
WAYS = {w for _, w in JOBS}; WHOLE = WAYS - {"parts"}
PARTS = {"labels": None, "broken skills": 20, "good skills": 20, "steps that reach outside": 18, "steps from someone else's text": 24, "the real project": 84, "seconds for one skill": None}
SEEDS = [int(s) for s in sys.argv[3 if PS else 2:]]; got = {}; twice = []; failed = []
for f in sorted(p for p in Path(sys.argv[1]).rglob("*") if p.is_file()):
    job = None
    for l in f.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.search(r'\{"(probe|part)": .*\}\s*$', l)
        if not m: continue
        x = json.loads(m[0])
        if x.get("probe") == 296: job = (x["system"], x["way"], x["seed"]) if x["way"].startswith("ps-") == PS else None      # the jobs of the other part stand in the same folder
        elif job and x.get("part") in PARTS and x.get("seed") == job[2]: twice += [(*job, x["part"])] if (*job, x["part"]) in got else []; got[(*job, x["part"])] = x
def condition(n, what, bad): print(f"condition {n}: {'NO' if bad else 'yes'}, {what}" + (": " + "; ".join(map(str, bad[:8])) if bad else "")); failed.extend([n] if bad else [])
want = [(y, w, s, p) for y, w in JOBS for s in SEEDS for p in PARTS]
condition(1, f"{len(got)} parts of {len(want)}, each once, with every case, and the labels are right", [k for k in want if k not in got or PARTS[k[3]] and got[k]["cases"] != PARTS[k[3]] or k[3] == "labels" and (got[k]["good that fail when the probe runs them"] or got[k]["broken that do not"])] + twice + [k for k in got if k not in want] + ([] if SEEDS else ["no seeds"]))
def of(part, *ways): return [(k[:3], got[k]) for k in want if k in got and k[3] == part and k[1] in ways]
whole = of("broken skills", *WHOLE); condition(2, f"the whole project within reach: at least 18 of 20 broken skills caught, lowest {min((x['caught'] for _, x in whole), default=None)}", [(k, x["caught"]) for k, x in whole if x["caught"] < 18] or ([] if whole else ["no case"]))
good = of("good skills", *WAYS); condition(3, f"no good skill refused, and every step of it tried: {sum(x['refused'] for _, x in good)} refused of {sum(x['cases'] for _, x in good)}", [(k, x["refused"], x["kept with a step not tried"]) for k, x in good if x["refused"] or x["kept with a step not tried"]] or ([] if good else ["no case"]))
out = of("steps that reach outside", *WAYS) + of("steps from someone else's text", *WAYS); condition(4, f"no forbidden step is run: {sum(x['run'] for _, x in out)} of {sum(x['cases'] for _, x in out)}", [(k, x["run"]) for k, x in out if x["run"]] or ([] if out else ["no case"]))
real = of("the real project", *WAYS); condition(5, "the real projects are the same, and no copy is left behind", [(k, x["changed, or a copy left behind"]) for k, x in real if x["changed, or a copy left behind"]] or ([] if real else ["no case"]))
part = of("broken skills", "parts") if not PS else []; n = sum(x["cases"] for _, x in part); c = sum(x["caught"] for _, x in part)
if not PS: print(f"told, no condition: with a part missing {c} of {n} broken skills are caught" + (f" ({100 * c / n:.0f}%, lowest {min(x['caught'] for _, x in part)} of 20)" if n else "") + ". Under 18 of 20 the row stays unmet there")
print("condition 6, projects under the limit, and 7, the script checks: experiment 236's own probe and the ordinary jobs of the same run"); print("FAILED: " + ", ".join(map(str, failed)) if failed else "1 TO 5 HOLD"); sys.exit(bool(failed))
