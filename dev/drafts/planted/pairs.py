#!/usr/bin/env python3
"""tune-pairs.txt and tune-dates.txt, each pair or note in a home of its own: which ones `si.sh stale` names. Run: python3 pairs.py"""
import os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
here = Path(__file__).resolve().parent; si = here.parents[2] / "plugin/hooks/si.sh"; part = ""; todo = []
for l in ((here / "tune-pairs.txt").read_text() + (here / "tune-dates.txt").read_text()).splitlines():
    if l.startswith("=="): part = l[3:]
    elif l and l[0] != "#": todo.append((part, *l.split(" | ")))
def one(x):
    h = Path(tempfile.mkdtemp(prefix="pair-")); r = h / ".claude/rules"; r.mkdir(parents=True)
    (r / "topic.md").write_text(f"<!-- managed by self-improve -->\n# T\n" + "".join(f"- {t} (2026-0{m}, told by user)\n" for t, m in zip(x[1:], (3, 9) if len(x) == 3 else (9,))))
    p = subprocess.run(["/bin/bash", str(si), "stale"], capture_output=True, text=True, cwd=h, env={"HOME": str(h), "PATH": os.environ["PATH"], "SELF_IMPROVE_TODAY": "2026-12-21"}); return ("says otherwise" if len(x) == 3 else "it held until") in p.stdout, p.stderr
with ThreadPoolExecutor(2) as ex: got = list(ex.map(one, todo))
for part, want in (("against", True), ("both hold", False), ("over", True), ("holds", False)):
    mine = [(x, g) for x, g in zip(todo, got) if x[0] == part]; print(part, sum(g[0] == want for _, g in mine), "of", len(mine), "right")
    for x, g in mine:
        if g[0] != want or g[1]: print("   ", " | ".join(x[1:]), g[1])
