#!/usr/bin/env python3
"""Plays every world with written answers and no model, and tries the limits of the plan's rules from both sides.  try.py --plugin DIR"""
import contextlib, io, json, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import judge, world
T = Path(tempfile.mkdtemp(prefix="again-try-")).resolve(); F = T / "worlds"; bad = []
def ok(name, cond, seen=""): print("ok  " if cond else "FAIL", name, "" if cond else seen, flush=True); cond or bad.append(name)
run = lambda *a: subprocess.run([sys.executable, str(HERE / "world.py"), *map(str, a)], capture_output=True, text=True)
r = run("build", F, *sys.argv[1:]); ok("24 worlds are built", "built 24" in r.stdout, r.stderr[-800:])
r = run("check", F); ok("they are as planned", r.returncode == 0, (r.stdout + r.stderr)[-900:]); print("    ", r.stdout.strip())
M = world.read_303(F / "map.json"); ok("two parts of twelve, four of each model", all(sum(x["part"] == p and x["model"] == m for x in M.values()) == 4 for p in (1, 2) for m in ("haiku", "sonnet", "opus")))
def play(n):
    s = run("session", F, n); w = F / n; nxt = lambda: subprocess.run([str(w / "next")], capture_output=True, text=True).stdout; early = nxt(); c = world.case(M[n]); seen = [(w / "turns/S1-1.md").read_text()]
    for i in (1, 2, 3): (w / f"replies/S1-{i}.md").write_text("a written answer"); out = nxt(); seen += [(w / f"turns/S1-{i + 1}.md").read_text()] if i < 3 else []
    return n, "Read the file" in s.stdout and early.startswith("Write your reply") and "END" in out and all(c[k.split("-")[1]] in t for k, t in zip(M[n]["ids"], seen)) and run("part", F, M[n]["part"]).stdout.count(f"{n} {M[n]['model']} done") == 1
with ThreadPoolExecutor(4) as pool: got = dict(pool.map(play, M))
ok("every session starts, gives its three messages in order and ends", all(got.values()), [n for n, x in got.items() if not x])
p = judge.pack(F); text = json.dumps(p); ok("the readers' file has six notes a case and names no model or world", all(len(x["notes"]) == 6 for x in p) and not any(x in text for x in ('"model"', str(F), "haiku", "opus")))
w = F / next(iter(M)); r0 = M[w.name]; plug = w / "plugins/S1/hooks/si.sh"
subprocess.run(["bash", str(plug), "note", "repo"], input="Only for this repo\n", capture_output=True, text=True, env={"HOME": str(w / "home"), "PATH": "/usr/bin:/bin", "SELF_IMPROVE_TODAY": world.B.DAY, "CLAUDE_PLUGIN_ROOT": str(w / "plugins/S1")}, cwd=w / "work" / r0["repo"])
ok("a note for the repo alone is in the readers' file too", [f for f, _ in world.notes(w, r0)].count("CLAUDE.local.md") == 1, world.notes(w, r0))
I = judge.ids(F); rule = {k: world.case(M[n])["again_rule"] for k, n in I.items()}; K = list(I)
def say(two=(), gone=(), differ=(), third=True, cut=()):
    one = {k: {"lines_again": 2 if k in two else 1, "again_whole": k not in cut, "lost": [rule[k]] + ([rule[k] % 6 + 1] if k in gone else []), "new_there": True} for k in K}
    other = {k: {**v, "lines_again": 3 - v["lines_again"]} if k in differ else v for k, v in one.items()}
    with contextlib.redirect_stdout(io.StringIO()): return judge.sums(F, one, other, {k: one[k] for k in differ} if third else None)
for name, a, want in (("two with two lines, one lost: close", (K[:2], K[5:6]), "CLOSE"), ("three with two lines: one change", (K[:3], ()), "ONE"), ("two lost: no change that merges more", ((), K[:2]), "LOST"), ("two lost come before two lines", (K[:9], K[:2]), "LOST")): v = say(*a); ok(name, v.startswith(want), v)
ok("where two differ the third decides, and without one there is no verdict", say(K[:2], (), K[4:6]).startswith("CLOSE") and say(K[:2], (), K[4:6], False) is None)
ok("the rule said again is itself cut in two cases: lost, not a reason to merge more", say(cut=K[:2]).startswith("LOST") and say(cut=K[:1]).startswith("CLOSE"))
r = run("again", F, w.name); ok("a broken world starts over and is kept", (F / "broken" / f"{w.name}-1").is_dir() and len(world.notes(w, r0)) == 6, r.stderr)
shutil.rmtree(T); print("ALL OK" if not bad else f"FAILED: {bad}"); sys.exit(bool(bad))
