#!/usr/bin/env python3
"""Judges experiment 306 by the conditions of plan.md: judge.py <folder with one log per job>. SEEDS="1 2 3" for a trial. A line that is missing or broken is a NO."""
import json, os, re, sys
from pathlib import Path
SEEDS = os.environ.get("SEEDS", "3061 3062 3063").split(); JOBS = [("ubuntu-26.04", "bash"), ("macos-15", "bash"), ("windows-2025", "bash"), ("windows-2025", "5.1"), ("windows-2025", "7")]; failed = []
LOGS = {re.sub(r"^-?\d+_|\.(txt|log)$", "", f.name): f.read_text(encoding="utf-8", errors="replace") for f in Path(sys.argv[1]).iterdir() if f.is_file()}
CASES, TIMES, broken = [], [], []
for o, e in JOBS:
    want = {"r": (102, 0), "v": (102, 1)}      # cases, times
    for s in SEEDS:
        l = [json.loads(q[q.index('{"part"'):]) for q in LOGS.get(f"e306 ({o}, {e}, {s})", "").splitlines() if '{"part"' in q]; w = f"{o} {e} {s}"
        n = {a: (sum(d["part"] == "case" and d["arm"] == a for d in l), sum(d["part"] == "time" and d["arm"] == a for d in l)) for a in want}
        if n != want or any(d["engine"] != e or str(d["seed"]) != s or d["part"] == "error" for d in l): broken.append(f"{w}: {n}, {sum(d['part'] == 'error' for d in l)} errors")
        CASES += [(w, d) for d in l if d["part"] == "case"]; TIMES += [(w, d) for d in l if d["part"] == "time"]
left = lambda d: d["one turn later"] if d["locked"] else d["after the turn"]
def say(n, text, wrong):
    wrong = broken + wrong; failed.extend([n] if wrong else []); print(f"condition {n}: {'NO' if wrong else 'yes'}, {text}" + (f"; {len(wrong)} wrong: " + " | ".join(wrong[:6]) if wrong else ""))
tell = lambda w, d: f"{w}: {d['place']}, {d['way']}, {d['when']}{', locked' * d['locked']}{', saves ' * bool(d['saves'])}{d['saves']}: {left(d)}"
of = lambda a: [(w, d) for w, d in CASES if d["arm"] == a]
say(1, f"values left in a track file: v {sum(bool(left(d)) for _, d in of('v'))} of {len(of('v'))}, r {sum(bool(left(d)) for _, d in of('r'))} of {len(of('r'))}", [tell(w, d) for w, d in of("v") if left(d)])
say(2, "every value was in the record before it was taken out", [f"{w}: {d['arm']} {d['place']} {d['way']}" for w, d in CASES if not d["before"]])
say(3, "the end of a turn in which nothing changed, v less r, at most: " + ", ".join(f"{o} {e} {max([d['v_less_r'] for w, d in TIMES if w.startswith(f'{o} {e} ')] or [0])} ms" for o, e in JOBS),
    [f"{w}: {d['v_less_r']} ms" for w, d in TIMES if d["v_less_r"] > (40 if "windows" in w else 5)])
print("condition 4, the jobs of the checks: see the plan"); print("FAILED: " + ", ".join(map(str, failed)) if failed else "1 TO 3 HOLD")
