"""Saving a note beside 120 others: r, t and r2, a copy of r, in turning order. python3 save5.py R T ROUNDS"""
import json, os, shutil, statistics, sys, tempfile, time
from pathlib import Path
sys.dont_write_bytecode = True; sys.path[:0] = ["dev", "dev/meaning"]; import test_meaning as t
t.SET = Path("dev/drafts/meaning-5/work").resolve(); W = t.read("eight-opus.json"); topic = sorted(W)[0]; T = Path(tempfile.mkdtemp()).resolve(); P = {}
for k, src in (("r", sys.argv[1]), ("t", sys.argv[2]), ("r2", sys.argv[1])):
    P[k] = T / k; shutil.copytree(src, P[k])
    for p in [P[k], *P[k].rglob("*")]: os.utime(p, (1.7e9, 1.7e9))
home = {k: t.filled(p, W, 1) for k, p in P.items()}; ms = {k: [] for k in P}; order = list(P); n = int(sys.argv[3])
for i in range(n):
    for k in order[i % 3:] + order[:i % 3]:
        s = time.perf_counter(); out = home[k].note(topic, f"Made-up fact number {i} for the clock", "--with", W[topic][i % 4]); ms[k].append((time.perf_counter() - s) * 1000); assert out.startswith("Saved:"), out[:200]
d = lambda a, b, m=n: round(statistics.median(x - y for x, y in zip(ms[a][:m], ms[b][:m])), 1)
print(json.dumps({"saves each": n, **{f"ms {k}": round(statistics.median(v)) for k, v in ms.items()}, "t less r": d("t", "r"), "r2 less r": d("r2", "r"), "blocks of 8, t less r": [round(statistics.median(ms["t"][i:i + 8]) - statistics.median(ms["r"][i:i + 8])) for i in range(0, n - 7, 8)], "blocks of 8, r2 less r": [round(statistics.median(ms["r2"][i:i + 8]) - statistics.median(ms["r"][i:i + 8])) for i in range(0, n - 7, 8)]}))
shutil.rmtree(T, ignore_errors=True)
