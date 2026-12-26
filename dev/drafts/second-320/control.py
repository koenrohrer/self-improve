#!/usr/bin/env python3
"""How far do two equal versions lie apart?  control.py <plugin r> <plugin v>, from the top of the repo, with SEED: the lines with ids and paths of probe.py, asked of r, of r once more and of v, in changing order. Processor time in ms; on Windows the clock."""
import json, os, statistics, sys
from pathlib import Path
src = Path("dev/drafts/second-320/probe.py").read_text(encoding="utf-8").replace("range(280)", "range(56)"); a, b = src.split("\nfor e in ENGINES:")      # 6 KB: more rounds in the same time
g = {"__name__": "control", "__file__": "dev/drafts/second-320/probe.py"}; exec(compile(a + "\n# 4" + b.split("\n# 4")[1].split("\nfor what")[0], "probe", "exec"), g)
ms = {"r": [], "same as r": [], "v": []}; arms = list(ms); N = 90
for i in range(N):
    for k in range(3): x = arms[(i + k) % 3] if i % 2 else arms[(i - k) % 3]; ms[x].append(g["cost"](g["ARMS"][x[-1]], g["ID30"]))
less = lambda x: [m - r for r, m in zip(ms["r"], ms[x])]
for x in arms[1:]: d = sorted(less(x)); print(json.dumps({"part": "control", "what": x + " less r", "rounds": N, "r": round(statistics.median(ms["r"]), 1), "median of the differences": round(statistics.median(d), 2), "middle half": [round(d[N // 4], 1), round(d[3 * N // 4], 1)], "seed": g["SEED"]}), flush=True)
