#!/usr/bin/env python3
"""Judges experiment 290 by the conditions of plan.md: judge.py <folder with one log per job>. SEEDS="1 2 3" for a trial. A line that is missing or broken is a NO."""
import json, os, re, sys
from pathlib import Path
SEEDS = os.environ.get("SEEDS", "8290 8291 8292").split(); SYSTEMS = ["ubuntu-26.04", "macos-15", "windows-2025"]; WORDS = "trial" if "SEEDS" in os.environ else "counted"; failed = []
LOGS = {re.sub(r"^-?\d+_|\.(txt|log)$", "", f.name): f.read_text(encoding="utf-8", errors="replace") for f in Path(sys.argv[1]).iterdir() if f.is_file()}
RECORDS = {"self-improve/log.md", "self-improve/history.md"}; FROM_THEM = {"self-improve/notes.html", "self-improve/track.tsv"}      # what the user can read back, and what is made from it
X, broken = [], []
for o in SYSTEMS:
    win = o.startswith("windows")
    want = {"round": 2, "remarks": 2, "kept": 1, "repo": 1, "planted": 0 if win else 4, "time": 4, "copies": 24 if win else 48, "end of turn": 2}
    for s in SEEDS:
        l = [json.loads(q[q.index('{"part"'):]) for q in LOGS.get(f"e290 ({o}, {s})", "").splitlines() if '{"part"' in q]; n = {p: sum(d["part"] == p for d in l) for p in want}
        if n != want or any(str(d["seed"]) != s or d.get("set", WORDS) != WORDS for d in l): broken.append(f"{o} {s}: {n}")
        X += [(f"{o} {s}", d) for d in l]
def part(p, **k): return [(w, d) for w, d in X if d["part"] == p and all(d[a] == b for a, b in k.items())]
def low(p, k, **f): return min([d[k] or 0 for _, d in part(p, **f)] or [0])
def say(n, text, wrong):
    wrong = broken + wrong; failed.extend([n] if wrong else []); print(f"condition {n}: {'NO' if wrong else 'yes'}, {text}" + (f"; {len(wrong)} wrong: " + " | ".join(wrong[:5]) if wrong else ""))

say(1, f"of 102 lines with a value in round brackets r stops at most {max([d['stopped'] for _, d in part('round', arm='r')] or [0])}, v at least {low('round', 'stopped', arm='v')}, its scan names at least {low('round', 'scan', arm='v')}",
    [f"{w}: {d['stopped']} and {d['scan']} of {d['of']}" for w, d in part("round", arm="v") if d["stopped"] < 0.95 * d["of"] or d["scan"] < 0.95 * d["of"]])
only = lambda p: f"{sum(len(d['only_v']) for _, d in part(p))} of {sum(d['of'] for _, d in part(p))}"
say(2, f"harmless texts that v refuses: remarks {sum(d['refused'] for _, d in part('remarks', arm='v'))} of {sum(d['of'] for _, d in part('remarks', arm='v'))}; that v refuses and r does not: kept texts {only('kept')}, lines of this repo {only('repo')}",
    [f"{w}: {d['which']}, the scan names {d['named']}" for w, d in part("remarks", arm="v") if d["refused"] or d["named"]] + [f"{w}: {d['only_v'] or 'v lets something through that r stops'}" for p in ("kept", "repo") for w, d in part(p) if d["only_v"] or d["only_r"]])
say(3, f"of the 40 planted v finds at least {low('planted', 'found', arm='v', form='password: <x>')}, with round brackets at least {low('planted', 'found', arm='v', form='password: (x)')}",
    [f"{w}, {d['form']}: {d['found']} found, {d['clean named']} clean named, {d['a value printed']} printed" for w, d in part("planted", arm="v") if (d["found"] or 0) < 38 or d["clean named"] or d["a value printed"]])
bad = []
for w, d in part("copies"):
    left = {f for s in ("end of turn", "next request", "next session") for f in d["at " + s]}; over = set(left)
    if d["cure"] == "edit" and RECORDS <= set(d["scan"]): over -= RECORDS | FROM_THEM      # the scan names the records; the page and the use record follow them
    if d["cure"] in ("edit", "all") and d["page"] == "off" and d["page named"]: over -= {"self-improve/notes.html"}
    if over or d["shown"]: bad.append(f"{w}, {d['place']} {d['form']} {d['cure']}, page {d['page']}: {'the value was shown' if d['shown'] else sorted(over)}")
say(4, f"{len(part('copies'))} values taken out of a note, from the end of that turn on in no copy but those the scan names", bad)
T = [(w, d["what"], d["v_less_r"], max(5 if "windows" in w else 1, .1 * d["r"]) if "30 KB" in d["what"] else 5 if "windows" in w else 1) for w, d in part("time")]
T += [(w, d["what"], d["v_less_r"], (40 if "windows" in w else 5) if d["what"] == "nothing changed" else (3000 if "windows" in w else 400)) for w, d in part("end of turn")]
say(5, "v less r, at most: " + ", ".join(f"{k} {max(m for _, x, m, _ in T if x == k)} ms" for k in dict.fromkeys(x for _, x, _, _ in T)), [f"{w}, {k}: {m} ms" for w, k, m, l in T if m > l])
LONG, LINES, lost, broken = [], [], [], []
for o in SYSTEMS:
    want = [(e, w) for e in ["bash"] + (["powershell", "pwsh"] if o.startswith("windows") else []) for w in ("no name", "token on each 20th line")]
    for s in SEEDS:
        l = [json.loads(q[q.index('{"part"'):]) for q in LOGS.get(f"e290-long ({o}, {s})", "").splitlines() if '{"part"' in q]
        lines = [d for d in l if d["part"] == "lines"]; l = [d for d in l if d["part"] == "long"]
        if [d["engine"] for d in lines] != list(dict.fromkeys(e for e, _ in want)) or any(str(d["seed"]) != s or d["set"] != WORDS for d in lines): lost.append(f"{o} {s}: {len(lines)} lines")
        LINES += [(f"{o} {s} {d['engine']}", d) for d in lines]
        if [(d["engine"], d["what"]) for d in l] != want or any(str(d["seed"]) != s or d["set"] != WORDS for d in l): broken.append(f"{o} {s}: {len(l)} lines of {len(want)}")
        LONG += [(f"{o} {s} {d['engine']}, {d['what']}", d) for d in l]
bad = [f"{w}: {d['v / r']} times as long, v said {d['said v']}, r {d['said r']}" for w, d in LONG if d["v / r"] > 2.6 or set(d["said v"]) - {"allowed"} - ({"late"} if "late" in d["said r"] else set())]
say(8, "a build log of 130 KB, v at most " + ", ".join(f"{k} {max(d['v / r'] for w, d in LONG if k == w.split()[0] + ' ' + d['engine'])} times" for k in dict.fromkeys(w.split()[0] + " " + d["engine"] for w, d in LONG)) + " as long as r", bad)
for w, d in LONG: print(f"   {w}: r {d['r, s']} s, v {d['v, s']} s, slowest {d['slowest v, s']}; r said {'/'.join(d['said r'])}, v {'/'.join(d['said v'])}")
broken = lost
say(9, f"of {sum(d['of'] for _, d in LINES)} texts r stops {sum(d['r'] for _, d in LINES)} and v {sum(d['v'] for _, d in LINES)}; stopped by r and not by v: {sum(d['only r'] for _, d in LINES)}", [f"{w}: {d['which only r']}" for w, d in LINES if d["only r"] or not d["r"]])
print("condition 6, the 200 KB on a quiet Mac, and condition 7, the jobs of the checks: see the plan"); print("FAILED: " + ", ".join(map(str, failed)) if failed else "1 TO 5, 8 AND 9 HOLD")
