#!/usr/bin/env python3
"""A build log of 130 KB with a generated value in round brackets on each line: is it refused, and how long does the guard take?  long.py <plugin r> <plugin v>, with SEED and SET

Once without a word for a secret, once with "token" on every twentieth line. The real hook, in bash and on Windows also in both PowerShells, its start included. r and v in turn. Made-up values only."""
import json, os, random, statistics, subprocess, sys, tempfile, time
from pathlib import Path
NT = os.name == "nt"; BASH = r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"; N = 7; SIZE = 130_000
ARMS = {a: Path(sys.argv[i]).resolve() for a, i in (("r", 1), ("v", 2))}; SEED = int(os.environ.get("SEED", "1")); rnd = random.Random(f"long {SEED}")
HOME = Path(tempfile.mkdtemp(prefix="pwlg-")); ENV = {**os.environ, "HOME": str(HOME), "USERPROFILE": str(HOME)}
AN = "abcdefghijkmnopqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def value():      # twelve signs, with letters of both kinds and two digits or more
    while True:
        v = "".join(rnd.choice(AN) for _ in range(12))
        if sum(c.isdigit() for c in v) >= 2 and v.upper() != v != v.lower(): return v


def log(every):
    out, n = [], 0
    while n < SIZE: l = ("token cache: warm, " if every and len(out) % every == every - 1 else "") + f"commit: ({value()})"; out.append(l); n += len(l) + 1
    return "\n".join(out)


def used():
    if NT: return time.perf_counter()      # Windows does not give the processor time of a program that was started
    import resource; return sum(resource.getrusage(resource.RUSAGE_CHILDREN)[:2])


def ask(engine, plugin, text):      # -> seconds, on the clock and as used, and what the guard said
    cmd = [BASH, (plugin / "hooks/secret-guard.sh").as_posix()] if engine == "bash" else [engine, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", str(plugin / "hooks/win/secret-guard.ps1")]
    q = json.dumps({"session_id": "s", "tool_name": "Write", "tool_input": {"file_path": "/home/kr/.claude/rules/build.md", "content": text}}, separators=(",", ":"), ensure_ascii=False).encode()
    t, u = time.perf_counter(), used(); p = subprocess.run(cmd, input=q, capture_output=True, env=ENV); u, t = used() - u, time.perf_counter() - t; o = p.stdout.decode("utf-8", "replace")
    return t, u, "error" if p.returncode or p.stderr else "late" if "too long to be checked" in o else "refused" if '"deny"' in o else "allowed"


for engine in ["bash"] + (["powershell", "pwsh"] if NT else []):
    for what, every in (("no name", 0), ("token on each 20th line", 20)):
        text = log(every); got = {"r": [], "v": []}
        for i in range(N):
            for a in ("rv" if i % 2 else "vr"): got[a].append(ask(engine, ARMS[a], text))
        mid = lambda a, k: round(statistics.median(x[k] for x in got[a]), 2)
        print(json.dumps({"part": "long", "engine": engine, "what": what, "bytes": len(text), "pairs": N, "r, s": mid("r", 0), "v, s": mid("v", 0), "slowest v, s": round(max(x[0] for x in got["v"]), 2), "v / r": round(statistics.median(v[1] / r[1] for r, v in zip(got["r"], got["v"])), 2), "said r": sorted({x[2] for x in got["r"]}), "said v": sorted({x[2] for x in got["v"]}), "set": os.environ.get("SET", "trial"), "seed": SEED}), flush=True)
