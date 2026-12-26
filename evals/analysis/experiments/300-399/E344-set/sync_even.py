#!/usr/bin/env python3
"""The time of a sync, v over r, measured evenly (experiment 344): sync_even.py <r> <v>, with SEED and N. Every random series of two computers runs in both orders, r first and v first, at random places among the others,
and series that are not measured keep the other cores busy until the last measured one is done. One ratio per series: the two times of v over the two of r. Every single time is printed."""
import os, random, statistics, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
def even(ts, r, v, seed, n):      # -> the median, the ratios, what was wrong
    cores = max(2, os.cpu_count() or 2); jobs = [(i, o) for i in range(n) for o in ("rv", "vr")]; random.Random(f"even {seed}").shuffle(jobs); left = [len(jobs)]; T = {i: {"r": [], "v": []} for i in range(n)}; wrong = []
    def one(job):
        i, order = job
        for arm in order:
            t = time.perf_counter(); bad = ts.series(seed * 1000 + i, {"r": r, "v": v}[arm])[0]; T[i][arm].append(time.perf_counter() - t)
            if bad: wrong.append((arm, bad))
        left[0] -= 1
    def fill(j):
        while left[0]: ts.series(seed * 1000 + 900 + j, r)
    with ThreadPoolExecutor(cores) as ex: [f.result() for f in [*(ex.submit(one, j) for j in jobs), *(ex.submit(fill, j) for j in range(cores - 1))]]
    for i in T: print(f"     series {i}: r " + " ".join(f"{x:.1f}" for x in T[i]["r"]) + ", v " + " ".join(f"{x:.1f}" for x in T[i]["v"]), flush=True)
    ratios = [sum(x["v"]) / sum(x["r"]) for x in T.values()]; return statistics.median(ratios), ratios, wrong
if __name__ == "__main__":
    a = [Path(x).resolve() for x in sys.argv[1:3]]; sys.argv = sys.argv[:1]; sys.path.insert(0, str(Path(__file__).resolve().parents[2])); import test_sync as ts
    t = time.time(); m, x, wrong = even(ts, *a, int(os.environ["SEED"]), int(os.environ["N"])); assert not wrong, wrong
    print(f"{os.environ.get('NAME', '')} median {m:.3f} of {len(x)} series, {min(x):.2f} to {max(x):.2f}, {time.time() - t:.0f} s", flush=True)
    want = os.environ.get("WANT")      # "same": within 1.10 either way; "slower": past 1.10
    if want: good = 1 / 1.10 <= m <= 1.10 if want == "same" else m > 1.10; print("passed" if good else f"NOT PASSED: {want}"); sys.exit(not good)
