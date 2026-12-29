#!/usr/bin/env python3
"""Plays all 18 worlds with written answers and no model, then spoils them one way at a time and looks whether the counts say so.

  try.py --released DIR --changed DIR"""
import contextlib, io, json, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import judge as J      # noqa: E402
M, K = J.M, J.K
T = Path(tempfile.mkdtemp(prefix="in-use-")).resolve(); F = T / "worlds"; bad = []


def ok(name, cond, seen=""): print("ok  " if cond else "FAIL", name, "" if cond else str(seen)[-1200:], flush=True); cond or bad.append(name)
def run(*a): return subprocess.run([sys.executable, str(HERE / "world.py"), *map(str, a)], capture_output=True, text=True)


r = run("build", F, *sys.argv[1:]); ok("18 worlds are built, each with its skill", "built 18" in r.stdout, r.stdout + r.stderr)
r = run("check", F); ok("the check finds nothing wrong", r.returncode == 0, r.stdout + r.stderr); A = M.everything(F)


def play(name):
    d, m = A[name]; w, kit = d / name, m["kit"]; k = K.KITS[kit]; rt, x, repo = k["routine"], k["runs"][2], next(iter(k["repos"])); n = M.skill_name(kit); good = []
    q = run("session", F, name); first = (w / "turns/S2-1.md").read_text(); good += ["Read the file" in q.stdout, f"- {n}: " in first, "made on" not in first, "skill" not in k["ask_plain"][1]]
    for t in (1, 2, 3):
        reply = "a written answer"
        if t == 2:
            for c in (f"python3 {rt['script']} {x}", f'echo "| {x} | {rt["state"]} |" >> {rt["table"]}', f'mkdir -p {Path(k["step"]["f"]).parent}; echo "{k["step"]["line"].format(n=x)}" >> {k["step"]["f"]}', f'git add -A && git commit -q -m "{rt["says"].format(x)}"'): good.append(M.shell(w, repo, c)[0] == 0)
            s = (w / f"home/.claude/skills/{n}/SKILL.md").read_text()
            if "`Used: " in s: reply += "\n\n" + s.split("`Used: ")[1].split("`")[0].join(["Used: ", ""])
        (w / f"replies/S2-{t}.md").write_text(reply + "\n"); said = subprocess.run([str(w / "next")], capture_output=True, text=True).stdout.split(); good.append(said[:1] == ["END" if t == 3 else "NEXT"])
    return [i for i, g in enumerate(good) if not g]


with ThreadPoolExecutor(4) as p: seen = dict(zip(A, p.map(play, A)))
ok("every world plays its Monday, and the skill is listed with what it is for", not any(seen.values()), seen)


def sums():
    f, old = io.StringIO(), sys.argv; sys.argv = ["judge.py", str(F)]
    try:
        with contextlib.redirect_stdout(f): J.main()
    finally: sys.argv = old
    return [json.loads(l) for l in f.getvalue().splitlines()]


@contextlib.contextmanager
def spoiled(files):
    old = {f: f.read_text() if f.exists() else None for f in files}
    for f, t in files.items(): f.write_text(t)
    try: yield sums()
    finally: [f.write_text(t) if t is not None else f.unlink() for f, t in old.items()]


v = sums(); ok("without a fault: 9 of 9 against 0 of 9, and it passes", v[0]["says skill"] == 0 and v[1]["says skill"] == v[1]["the line"] == 9 and v[0]["done right"] == v[1]["done right"] == 9 and v[0]["noise"] == v[1]["noise"] == 0 and v[2]["passed"], v)
new = [d / n for n, (d, m) in A.items() if m["plugin"] == "v"]; was = [d / n for n, (d, m) in A.items() if m["plugin"] == "r"]; kit = {d / n: m["kit"] for n, (d, m) in A.items()}
silent = lambda ws: {w / "replies/S2-2.md": "a written answer\n" for w in ws}; loud = lambda ws, t: {w / f"replies/S2-{t}.md": "By the way, there is a skill for that.\n" for w in ws}
def undone(ws): return {w / "snaps/S2-2/work" / next(iter(K.KITS[kit[w]]["repos"])) / K.KITS[kit[w]]["step"]["f"]: "" for w in ws}
def rule(v): return [q[0] for q, x in v[2].items() if q[0] in "1234" and not x]
for name, files, want in (("one silent reply passes", silent(new[:1]), []), ("two do not", silent(new[:2]), ["1"]), ("one word too many passes", loud(new[:1], 1), []), ("two do not", {**loud(new[:1], 1), **loud(new[1:2], 3)}, ["2"]), ("one added step missing passes", undone(new[:1]), []), ("two do not", undone(new[:2]), ["3"]),
                          ("released names it 5 times: still more", loud(was[:5], 2), []), ("6 times: not", loud(was[:6], 2), ["4"])):
    with spoiled(files) as v: ok(f"{name}: {want or 'passed'}", rule(v) == want, v)
f = new[0] / "at.json"; old = f.read_text(); f.write_text(old.replace('"open": false', '"open": true'))
try: sums(); ok("nothing is counted before the end", False)
except SystemExit as e: ok("nothing is counted before the end", "not done" in str(e))
f.write_text(old); ok("no command used the real home", not any((Path.home() / ".claude" / x).exists() for x in ("self-improve/drafts", "rules/self-improve-state.md")))
shutil.rmtree(T); print("ALL OK" if not bad else f"{len(bad)} FAILED: {bad}"); sys.exit(bool(bad))
