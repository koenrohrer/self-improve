"""Experiment 203: a statement on a line of its own. python3 E203-probe.py <plugin of r> <plugin of v>, with SEED, from the top of the repo. Uses the user messages of earlier experiments; prints counts and times only."""
import json, os, random, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
BASH = "/bin/bash" if os.name != "nt" else r"C:\Program Files\Git\bin\bash.exe"
ARMS = {"r": Path(sys.argv[1]).resolve(), "v": Path(sys.argv[2]).resolve()}; rnd = random.Random(int(os.environ.get("SEED", "1"))); DATA = Path("evals/analysis/data")
load = lambda f: json.loads((DATA / f"{f}.json").read_text(encoding="utf-8"))
def texts(x):
    if isinstance(x, str): return [x]
    if isinstance(x, dict): return [x["text"]] if "text" in x else [t for v in x.values() for t in texts(v)]
    return [t for v in x for t in texts(v)] if isinstance(x, list) else []
one = lambda t: " ".join(t.split())
MSG = sorted({one(t) for f in ("heldout", "batch3", "batch4", "batch5") for t in texts(load(f))} | {one(x["plain"]) for f in ("batch3", "batch4", "batch5") for x in load(f) if x.get("plain")} | {one(t) for f in ("e50_requests", "e51_requests") for t in texts(load(f)["other"])})
if os.environ.get("N"): MSG = rnd.sample(MSG, int(os.environ["N"]))
def ask(a):
    arm, p = a
    with tempfile.TemporaryDirectory() as d: return subprocess.run([BASH, (ARMS[arm] / "hooks/si.sh").as_posix(), "prompt"], input=json.dumps({"session_id": "s", "cwd": d, "prompt": p}).encode(), capture_output=True, env={**os.environ, "HOME": d, "USERPROFILE": d}).stdout.decode("utf-8", "replace").replace(d, "~")
hit = lambda o: "this request may" in o and "repeat a workflow" not in o
def many(arm, ps):
    with ThreadPoolExecutor(3) as ex: return list(ex.map(ask, [(arm, p) for p in ps]))
alone = {a: many(a, MSG) for a in ARMS}
S = [m for m, o in zip(MSG, alone["v"]) if hit(o)]; Q = [m for m, o in zip(MSG, alone["v"]) if not hit(o) and len(m) < 200]; before = [rnd.choice(Q) for _ in S]
out = {"part": "statements", "messages": len(MSG), "one line, same answer from both arms": sum(x == y for x, y in zip(alone["r"], alone["v"])), "statements seen alone": len(S)}
same = [hit(o) for o in many("v", [q + " " + s for q, s in zip(before, S)])]; out["seen behind a request on the same line"] = sum(same)
for name, j in {"next line": "\n", "after an empty line": "\n\n", "in a list": "\n- ", "Windows line end": "\r\n"}.items():
    got = {a: [hit(o) for o in many(a, [q + j + s for q, s in zip(before, S)])] for a in ARMS}
    out[name] = {**{a: sum(got[a]) for a in ARMS}, "v misses, seen on the same line": sum(x and not y for x, y in zip(same, got["v"]))}
print(json.dumps(out), flush=True)
pairs = [(rnd.choice(Q), rnd.choice(Q)) for _ in range(150)]; flat = [hit(o) for o in many("v", [a + " " + b for a, b in pairs])]
two = {a: [hit(o) for o in many(a, [x + "\n" + y for x, y in pairs])] for a in ARMS}
W = ["error", "warning", "note", "module", "test", "file", "line", "value", "expected", "found", "path", "config"]
logs = ["what went wrong here?\n" + "\n".join(rnd.choice(["No tests found", "npm ERR! code 1", "    at run (index.js:3)", "2027-07-09 12:00:01 INFO started", "Traceback (most recent call last):", "- item", "wrong usage", ""]) + " " + " ".join(rnd.choice(W) for _ in range(4)) for _ in range(rnd.randint(10, 40))) for _ in range(40)]
print(json.dumps({"part": "requests without a statement", "pairs": 150, "seen on one line": sum(flat), "seen on two lines": {a: sum(two[a]) for a in ARMS}, "v only on two lines": sum(y and not x for x, y in zip(flat, two["v"])), "made-up logs": 40, "logs seen": {a: sum(hit(o) for o in many(a, logs)) for a in ARMS}}), flush=True)
T = {}
for name, p in {"one line": "run the tests", "two lines": "run the tests\nand the linter", "39 KB, 1000 lines": ("x" * 37 + "\n") * 1000, "480 KB, 12000 lines": ("x" * 39 + "\n") * 12000}.items():
    took = {a: [] for a in ARMS}
    for i in range(5):
        for a in (("r", "v") if i % 2 else ("v", "r")): t0 = time.time(); ask((a, p)); took[a].append(time.time() - t0)
    T[name] = {a: round(1000 * statistics.median(took[a])) for a in ARMS}; T[name]["v, longest"] = round(1000 * max(took["v"]))
print(json.dumps({"part": "ms", **T}), flush=True)
