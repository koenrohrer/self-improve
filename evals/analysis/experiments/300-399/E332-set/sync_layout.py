#!/usr/bin/env python3
"""The second part of the diagnosis of experiment 332, not a count: sync_layout.py <o> <v>. The measurement as it stood in the count, 8 pairs in the same layout (series SEED * 1000 + 0 to 7, the order rv, vr, rv, ...,
as many side by side as the machine has cores), over and over for MINUTES: o against v as in the count, and v against a second v. How often does it pass 1.10?"""
import os, statistics, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
O, V = (Path(x).resolve() for x in sys.argv[1:3]); sys.argv = sys.argv[:1]; sys.path.insert(0, str(Path(__file__).resolve().parents[2])); import test_sync as ts
SEED = int(os.environ["SEED"]); END = time.time() + 60 * float(os.environ["MINUTES"]); got = {"v over o": [], "v over v": []}
def round_(r, v):
    def one(i):
        out = {}
        for arm in ("rv", "vr")[i % 2]: t = time.perf_counter(); wrong = ts.series(SEED * 1000 + i, {"r": r, "v": v}[arm])[0]; out[arm] = time.perf_counter() - t; assert not wrong, wrong
        return out
    with ThreadPoolExecutor(max(2, os.cpu_count() or 2)) as ex: return [y["v"] / y["r"] for y in ex.map(one, range(8))]
n = 0
while time.time() < END:
    name = list(got)[n % 2]; x = round_(O if n % 2 == 0 else V, V); got[name].append(statistics.median(x)); n += 1; print(f"{name} {got[name][-1]:.3f} pairs " + " ".join(f"{y:.2f}" for y in x), flush=True)
for name, m in got.items(): print(f"all {name}: {len(m)} times, median {statistics.median(m):.3f}, {min(m):.3f} to {max(m):.3f}, past 1.10 {sum(x > 1.10 for x in m)} times", flush=True)
