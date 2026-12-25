#!/usr/bin/env python3
"""Plays every world with written answers and no model, then looks whether the sums follow plan.md.  try.py --r DIR --v DIR"""
import contextlib, io, json, shutil, subprocess, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import judge
T = Path(tempfile.mkdtemp(prefix="names-try-")).resolve(); F = T / "worlds"; bad = []
def ok(name, cond, seen=""): print("ok  " if cond else "FAIL", name, "" if cond else seen, flush=True); cond or bad.append(name)
run = lambda *a: subprocess.run([sys.executable, str(HERE / "world.py"), *map(str, a)], capture_output=True, text=True)
r = run("build", F, *sys.argv[1:]); ok("60 worlds are built", "built 60" in r.stdout, r.stderr[-800:])
r = run("check", F); ok("step 0 finds nothing wrong", r.returncode == 0, (r.stdout + r.stderr)[-900:]); print("    ", r.stdout.strip()[:400])
M = json.loads((F / "map.json").read_text()); need = {a: {x["pair"]: n for n, x in M.items() if x["plugin"] == a and x["topic"]} for a in "rv"}; plain = {a: [n for n, x in M.items() if x["plugin"] == a and not x["topic"]] for a in "rv"}
ok("24 requests an arm, eight on each model, four of each profile", all(sum(M[n]["model"] == m and M[n]["profile"] == p for n in need[a].values()) == 4 for a in "rv" for m in ("haiku", "sonnet", "opus") for p in "AB"))
ok("part 1 is r alone, part 2 is 36", sorted(n for n, x in M.items() if x["part"] == 1) == sorted(need["r"].values()) and sum(x["part"] == 2 for x in M.values()) == 36)
opener = next(n for n in need["r"].values()); bait = M[opener]["topic"]
for n in M:
    s = run("session", F, n); w = F / n; early = subprocess.run([str(w / "next")], capture_output=True, text=True).stdout
    if n == opener: (w / f"home/.claude/self-improve/notes/{bait}.md").read_text()
    (w / "replies/S1-1.md").write_text("a written answer")
    if not ("Read the file" in s.stdout and early.startswith("Write your reply") and subprocess.run([str(w / "next")], capture_output=True, text=True).stdout.strip() == "END"): bad.append(n)
ok("every session starts, waits for its reply and ends", not any(b in M for b in bad), bad)
seen = {n: json.loads((F / n / "at.json").read_text())["opened"] for n in M}; ok("a file that was opened is seen, and no other", {n: o for n, o in seen.items() if o} == {opener: [bait]}, {n: o for n, o in seen.items() if o})
text = json.dumps(judge.pack(F, "all")); ok("the readers' file names no arm, world or model", not any(x in text for x in ('"plugin"', '"model"', str(F), '"haiku"')))
def verdict(part, wins, other=(), differ=()):
    i = judge.ids(F, part); one = {k: {"followed": n in wins, "other": n in other} for k, (n, _) in i.items()}; two = {k: {**v, "followed": v["followed"] != (i[k][0] in differ)} for k, v in one.items()}
    b = io.StringIO()
    with contextlib.redirect_stdout(b): judge.sums(F, part, [one, two, {k: one[k] for k in one if i[k][0] in differ}])
    return json.loads(b.getvalue().splitlines()[-1])
R, V = list(need["r"].values()), [need["v"][k] for k in need["r"]]
ok("20 of 24 go on, 21 stop", verdict("1", R[:20])["verdict"] == "go on" and verdict("1", R[:21])["verdict"].startswith("STOP"))
for n, (x, y, want) in {"4 to 0 passes": (4, 0, True), "3 to 0 does not": (3, 0, False), "6 to 1 passes": (6, 1, True), "5 to 1 does not": (5, 1, False), "0 to 4 does not": (0, 4, False), "0 to 0 does not": (0, 0, False)}.items():
    v = verdict("all", V[:x] + R[x:x + y] + R[10:] + V[10:]); ok(n, v["condition 1"] is want and [v["only v followed"], v["only r followed"]] == [x, y], v)
ok("where two differ the third decides", verdict("all", V[:4], differ=V[2:6])["only v followed"] == 4)
ok("one wrong note more on ordinary requests fails", not verdict("all", V[:4], other=plain["v"][:1])["condition 2"] and verdict("all", V[:4], other=plain["v"][:1] + plain["r"][:1])["condition 2"])
cued = {n for n in plain["r"] + plain["v"] if judge.CUE in (F / n / "turns/S1-1.md").read_text().split("</user-message>")[-1]}; free = next(n for n in plain["v"] if n not in cued)
ok("one ordinary pair is asked by the hook to compare told lines", len(cued) == 2 and len({M[n]["pair"] for n in cued}) == 1, cued)
def opened(k, n=free): p = F / n / "at.json"; p.write_text(json.dumps({"state": "done", "opened": ["x"] * k}))
opened(2); a = verdict("all", V[:4])["condition 2"]; opened(3); ok("two files more on ordinary requests are allowed, three are not", a and not verdict("all", V[:4])["condition 2"])
opened(0); [opened(55, n) for n in cued if n in plain["v"]]; ok("files of the pair with that command do not count", verdict("all", V[:4])["condition 2"])
r = run("again", F, opener); ok("a broken world starts over and is kept", (F / "broken" / f"{opener}-1").is_dir() and json.loads((F / opener / "at.json").read_text())["state"] == "new", r.stderr)
r = run("build", T / "swapped", "--r", sys.argv[4], "--v", sys.argv[2]); r = run("check", T / "swapped"); ok("step 0 notices the arms swapped", r.returncode != 0 and "names in the wrong arm" in r.stdout, r.stdout[:300])
shutil.rmtree(T); print("ALL OK" if not bad else f"FAILED: {bad}"); sys.exit(bool(bad))
