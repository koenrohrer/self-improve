#!/usr/bin/env python3
"""What the failed condition of experiment 332 measured; a diagnosis, not a count: sync_time.py <o> <b> <v>. The random series of two computers, each run with four plugins side by side: o without the repairs of 328,
b with them, v with the change of 332, w the same as v. How far is the median of 8 pairs from 1 when both sides are the same? FROM: the first series, N: how many, in blocks of 8 as in the count."""
import os, random, statistics, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
O, B, V = (Path(x).resolve() for x in sys.argv[1:4]); sys.argv = sys.argv[:1]; sys.path.insert(0, str(Path(__file__).resolve().parents[2])); import test_sync as ts
ARMS = {"o": O, "b": B, "v": V, "w": V}; FROM = int(os.environ["FROM"]); N = int(os.environ["N"])
def one(i):
    out = {}; order = list(ARMS); random.Random(f"order {i} {os.environ.get('ROUND')}").shuffle(order)
    for a in order: t = time.perf_counter(); wrong = ts.series(FROM + i % 8 if os.environ.get("SAME") else FROM + i, ARMS[a])[0]; out[a] = time.perf_counter() - t; assert not wrong, wrong
    print(i, {a: round(s, 1) for a, s in sorted(out.items())}, flush=True); return out
with ThreadPoolExecutor(max(2, os.cpu_count() or 2)) as ex: x = list(ex.map(one, range(N)))
for p, q in ("vo", "vb", "bo", "wv"):
    r = [y[p] / y[q] for y in x]; print(f"{p} over {q}: median of all {len(r)} {statistics.median(r):.3f}, of each 8 " + " ".join(f"{statistics.median(r[i:i + 8]):.3f}" for i in range(0, N, 8)) + f"; single pairs {min(r):.2f} to {max(r):.2f}", flush=True)
