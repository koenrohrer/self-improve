#!/usr/bin/env python3
"""Judges experiment 255 by the conditions of plan.md. python3 judge.py <folder with one log per job>"""
import json, re, statistics, sys
from itertools import product
from pathlib import Path

LOGS, FAILED = {}, []
for f in Path(sys.argv[1]).iterdir():      # "12_name (a, b).txt" or "name (a, b).log", each line with GitHub's time in front
    if f.is_file(): LOGS[re.sub(r"^\d+_|\.(txt|log)$", "", f.name)] = [re.sub(r"^.*?\d{4}-\d\d-\d\dT[\d:.]+Z ", "", l) for l in f.read_text(encoding="utf-8", errors="replace").splitlines()]
def whole(job):      # what is wrong with a job as such
    if job not in LOGS: return [f"no log of {job}"]
    return [f"{job}: {m}" for m, bad in (("ended with an error", any("##[error]" in l for l in LOGS[job])), ("its log has no end", not any("Cleaning up orphan processes" in l for l in LOGS[job]))) if bad]
def rows(job, key="part"): return [json.loads(l) for l in LOGS[job] if l.startswith('{"%s"' % key)]
def condition(n, f):      # f gives (what is wrong, the numbers); a line that is not there or cannot be read is a NO
    try: bad, numbers = f()
    except Exception as e: bad, numbers = [f"something is missing or broken: {type(e).__name__} {e}"], ""
    if bad: FAILED.append(n)
    print(f"condition {n}: {'NO' if bad else 'yes'}, " + "; ".join([*bad[:8], *([f"and {len(bad) - 8} more"] if len(bad) > 8 else []), *([numbers] if numbers else [])]))
def end(): print("FAILED: " + " ".join(map(str, FAILED)) if FAILED else "ALL HOLD"); sys.exit(bool(FAILED))
def checks():      # every job of the checks workflow, by the matrix in checks.yml; docs may fail over the count in the changelog alone
    up = next(p for p in Path(__file__).resolve().parents if (p / ".github/workflows/checks.yml").exists()); jobs, bad = [], []
    for name, body in re.findall(r"^  ([\w-]+):[^\n]*\n((?:    .*\n|\s*\n)+)", (up / ".github/workflows/checks.yml").read_text(encoding="utf-8").split("\njobs:\n")[1] + "\n", re.M):
        if re.match(r"e\d", name): continue
        lists = [[x.strip().strip("\"'") for x in v.split(",")] for v in re.findall(r"^        \w+: \[([^\]]*)\]", body, re.M)]; jobs += [f"{name} ({', '.join(c)})" for c in product(*lists)] if lists else [name]
    for j in jobs:
        w = whole(j)
        if j == "docs" and j in LOGS: w = [x for x in w if "ended with an error" not in x] + [f"docs: {l}" for l in LOGS[j] if l.startswith("FAIL") and not l.startswith("FAIL changelog: the script-check count of the newest entry")] + ([] if any(re.match(r"\d+/\d+ passed", l) for l in LOGS[j]) else ["docs: no result"])
        elif not w: w = [f"{j}: {l}" for l in LOGS[j] if (m := re.match(r"(\d+)/(\d+) passed", l)) and m[1] != m[2]]
        bad += w
    return bad, f"{len(jobs)} jobs of the checks workflow, {len(bad)} complaints"

TONGUES = ["none", "C", "C.UTF-8", "en_US.UTF-8"]; JOBS = {("windows-2025", t): f"e255 (windows-2025, {t})" for t in TONGUES} | {(o, t): f"e255 ({o}, all)" for o in ("ubuntu-26.04", "ubuntu-24.04", "macos-15") for t in TONGUES}
def cut(arm):      # {(system, language): {place: the bytes cut there}}
    got = {}
    for (o, t), j in JOBS.items():
        if whole(j): raise ValueError(", ".join(whole(j)))
        at = [i for i, l in enumerate(LOGS[j]) if re.fullmatch(rf"\.\./{arm}/plugin \| language {re.escape(t)} \| 29 places, cut in \d+", l)]
        if len(at) != 1: raise ValueError(f"{j}: {len(at)} results of {arm} for the language {t}, with 29 places")
        n = int(LOGS[j][at[0]].split()[-1]); got[o, t] = {}
        for l in LOGS[j][at[0] + 1:at[0] + 1 + n]: place, _, b = l.strip().rpartition(": "); got[o, t][place] = b.split()
        if len(got[o, t]) != n or not all(re.fullmatch("[89AB][0-9A-F]", x) for b in got[o, t].values() for x in b): raise ValueError(f"{j}: the places of {arm} for {t} are not all there")
    return got
def one(): v = cut("v"); return [f"{o}, {t}: v cut in {len(p)}: {', '.join(p)}" for (o, t), p in v.items() if p], f"v cut in {sum(map(len, v.values()))} places in {len(v)} settings of system and language"
def two(): p = cut("r")["windows-2025", "none"]; return ([] if p else ["r is cut nowhere on Windows with no language: the fault was not met"]) + [f"{k}: {b}" for k, b in p.items() if b != ["A0"]], f"r on Windows with no language is cut in {len(p)} of 29 places"
def three():
    bad = []; r = cut("r")
    for (o, t), p in r.items():
        if o != "windows-2025" and p or o == "windows-2025" and "UTF-8" in t and set(p) - {"import list: heading"}: bad.append(f"{o}, {t}: r cut in {', '.join(p)}")
    return bad, "r on the other systems cut in " + str(sum(len(p) for (o, _), p in r.items() if o != "windows-2025")) + ", on Windows with UTF-8 in " + str([len(r["windows-2025", t]) for t in TONGUES[2:]])
for i, f in enumerate((one, two, three, checks), 1): condition(i, f)
end()
