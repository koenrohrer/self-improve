"""How long a session start takes on Windows beside a team server that never answers. Lab only, for GitHub's machines."""
import os, re, socket, statistics, subprocess, sys, threading, time, json
from pathlib import Path
src = Path("dev/test_team.py").read_text(encoding="utf-8"); top = src.split("# ---------- ", 1)[0]; exec(compile(top, "test_team_top", "exec"))
A = "# Rules\n- Deploys go out on Tuesdays (2026-10, told by the team)\n"
LOAD = os.environ.get("LOAD") == "1"
if LOAD: [subprocess.Popen([sys.executable, "-c", "while 1: pass"]) for _ in range(os.cpu_count())]
deaf = socket.socket(); deaf.bind(("127.0.0.1", 0)); deaf.listen(200); rows = {}; T0 = time.time(); n = 0
quiet = World({"conventions.md": A}, update=""); W = {}
for wait in ("3", "8"): W[wait] = World({"conventions.md": A}); git(W[wait].team, "remote", "set-url", "origin", f"http://127.0.0.1:{deaf.getsockname()[1]}/x.git")
def took(w, sid, **k): t = time.time(); w.start(sid, **k); return round(time.time() - t, 2)
while time.time() - T0 < 420:
    n += 1; rows.setdefault("quiet", []).append(took(quiet, f"q{n}"))
    for wait in W: rows.setdefault(wait, []).append(took(W[wait], f"s{n}", env={"SELF_IMPROVE_TEAM_WAIT": wait}))
    if n % 3 == 0: time.sleep(9)
for k, v in rows.items(): print("ROW", json.dumps({"load": LOAD, "wait": k, "n": len(v), "median": statistics.median(v), "max": max(v), "over 2.5 s more": sum(x > statistics.median(rows["quiet"]) + 2.5 for x in v), "all": v}), flush=True)
os._exit(0)
