#!/usr/bin/env python3
"""Judges the three plans of this folder by their conditions. python3 judge.py <folder with one log per job> [seeds]; JOBS names the jobs' beginning (eNNN)."""
import json, os, re, sys
from pathlib import Path
SEEDS = sys.argv[2:] or "6451 6452 6453".split(); E = os.environ.get("JOBS", "eNNN"); LOGS = {}; FAILED = []
for f in Path(sys.argv[1]).iterdir():      # "12_name (a, b).txt" or "name (a, b).log", each line with GitHub's time in front
    if f.is_file(): LOGS[re.sub(r"^\d+_|\.(txt|log)$", "", f.name)] = [re.sub(r"^.*?\d{4}-\d\d-\d\dT[\d:.]+Z ", "", l) for l in f.read_text(encoding="utf-8", errors="replace").splitlines()]
def log(job):
    if job not in LOGS: raise ValueError(f"no log of {job}")
    if any("##[error]" in l for l in LOGS[job]) or not any("Cleaning up orphan processes" in l for l in LOGS[job]): raise ValueError(f"{job} ended with an error or has no end")
    return LOGS[job]
def rows(job): return [json.loads(l) for l in log(job) if l.startswith('{"')]
def row(job, **want):
    got = [x for x in rows(job) if all(str(x.get(k, "")).startswith(v) for k, v in want.items())]
    if len(got) != 1: raise ValueError(f"{job}: {len(got)} lines of {want}")
    return got[0]
def condition(n, f):      # f gives (what is wrong, the numbers); a line that is not there or cannot be read is a NO
    try: bad, numbers = f()
    except Exception as e: bad, numbers = [f"something is missing or broken: {type(e).__name__} {e}"], ""
    if bad: FAILED.append(n)
    print(f"condition {n}: {'NO' if bad else 'yes'}, " + "; ".join([*bad[:8], *([numbers] if numbers else [])]))
BASH = [f"{E}-bash ({s})" for s in SEEDS]; ALONE = [(sh, f"{E}-alone ({sh}, {s})") for sh in ("5.1", "7") for s in SEEDS]; SHELLS = {"PowerShell 7": "no", "PowerShell 5.1": "no", "with bash": "yes"}
def r3_bash():
    d = [row(j, part="ordinary, ms")["v"][1] for j in BASH]; return [f"{x:+} ms" for x in d if not x <= 5], f"with Git Bash, an ordinary request, v less v without the record, one number per machine: {d} ms, at most 5"
def r3_alone():
    x = [row(j, shell=sh, part="ordinary, ms")["v"] for sh, j in ALONE]; d = [v[1] for v in x]; return [f"{v:+} ms" for v in d if not v <= 5], f"without Git Bash, v less r, PowerShell 5.1 and then 7: {d} ms, at most 5; the record alone (v less v that counts nothing, no condition): {[v[2] for v in x]} ms"
def r3_counts():
    bad = []; n = 0
    for j in BASH + [j for _, j in ALONE]:
        l = log(j); s = re.search(r"(\d+)\)$", j)[1]; p = [m for x in l if (m := re.match(r"(\d+)/(\d+) passed", x))]; n += any(x.startswith(f"replay {s}: ") for x in l)
        if len(p) != 1 or p[0][1] != p[0][2] or any(x.startswith("FAIL") for x in l): bad.append(f"{j}: {p[0][0] if p else 'no count'}")
    return bad + ([f"{n} replays"] if n != len(BASH) + len(ALONE) else []), f"{n} replays of 200 events, every count the model's"
def r3_text():
    l = [x for sh, j in ALONE for x in log(j) if x.startswith(f"{sh} lines in track.new")]; bad = [x for x in l if not x.endswith("same answer: True")]; return bad + ([] if len(l) == len(ALONE) else [f"{len(l)} lines"]), f"{len(l)} machines, the same answer with and without the record"
def r40_time():
    x = {j: [row(j, part=p)["v"][0] for p in ("500 KB of a log", "500 KB of many different words")] for j in BASH}; return [f"{j}: {v}" for j, v in x.items() if max(v) >= 1000], f"500 KB of a log, and of many different words: {list(x.values())} ms, under 1,000"
def r40_same():
    bad = []; n = k = c = 0
    for system in ("git-bash", "linux-as-git-bash", "linux", "mac"):
        for s in SEEDS:
            x = row(f"{E}-same ({system}, {s})", part="same answers"); n += x["requests"]
            if not (x["requests"] == 120 == x["same"] == x["same with the count of ways"] == x["exit 0 without an error"]): bad.append(f"{system}, {s}: {x['same']} of {x['requests']} the same, requests {x['differ'][:9]} differ")
            if "git-bash" in system:
                k += x["by the new way, awk"]; c += x["by the new way, cut"]
                if x["by the new way, awk"] < 90 or x["by the new way, cut"] < 15 or x["awk gave nothing"]: bad.append(f"{system}, {s}: the new way taken {x['by the new way, awk']} and {x['by the new way, cut']} times, awk without an answer {x['awk gave nothing']}")
            if system == "git-bash" and not x["released, 6,000 characters: other answer or files"]: bad.append(f"{system}, {s}: the plugin with 6,000 characters answers the same, so these requests show nothing")
    return bad, f"{n} requests, the new way taken by {k} (awk) and {c} (cut)"
def folder(sh_, s, **k): return row(f"{E}-folder ({SHELLS[sh_]}, {s})", **k)
def r50_stopped():
    bad = []; k = n = 0
    for sh in SHELLS:
        for s in SEEDS:
            folder(sh, s, arm=f"{sh}, r", part="writes"); x = folder(sh, s, arm=f"{sh}, v", part="writes"); k += x["keys in the notes' folders"]; n += x["stopped"]
            if x["wrong"] or x["stopped"] != 14 or x["written"] != 7 or x["written elsewhere"] != x["keys elsewhere"]: bad.append(f"{sh}, {s}: {json.dumps(x['wrong'])[:300]}")
    return bad, f"{n} of {k} writes of a key stopped"
def r50_quiet(): bad = [f"{sh}, {s}: {n}" for sh in SHELLS for s in SEEDS if (n := folder(sh, s, arm=f"{sh}, v", part="writes")["hooks that failed"])]; return bad, "hooks that failed: " + str(len(bad))
def r50_ms():
    d = {sh: [folder(sh, s, shell=sh)["an ordinary command"]["v - r, median of pairs"] for s in SEEDS] for sh in SHELLS}; return [f"{sh}: {sorted(x)[len(x) // 2]:+} ms" for sh, x in d.items() if sorted(x)[len(x) // 2] > 30], f"an ordinary command, v less r: {d} ms, the median at most 30"
def r50_planted():      # each job says how many of its checks passed
    said = {}; bad = []
    for j in ("windows-without-git-bash (planted)", "windows-without-git-bash (app)", f"{E}-planted (2.1.138)", f"{E}-planted (2.1.139)"):
        m = [x for x in (re.fullmatch(r"(\d+)/(\d+) passed", l.strip()) for l in log(j)) if x]; said[j] = m[-1][0] if m else "no answer"
        did = "Run python dev/test_windows.py planted" if j.endswith("bash (planted)") else "no planted program is started"      # that script names a check only when it fails, so there it is the call that counts
        if not m or m[-1][1] != m[-1][2] or m[-1][1] == "0" or not any(did in l for l in log(j)): bad.append(f"{j}: {said[j]}")
    return bad, f"no planted program started: {', '.join(said.values())}"
for n, f in {"3.1": r3_bash, "3.2": r3_alone, "3.3": r3_counts, "3.4": r3_text, "40.1": r40_time, "40.2": r40_same, "50.1": r50_stopped, "50.2": r50_quiet, "50.3": r50_ms, "50.5": r50_planted}.items(): condition(n, f)
print("FAILED: " + " ".join(FAILED) if FAILED else "ALL HOLD"); sys.exit(bool(FAILED))
