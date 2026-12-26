#!/usr/bin/env python3
"""Plays every world with written answers and no model, through the plugin's real hooks, then spoils them and looks whether the counts say so.  try.py --plugin DIR"""
import contextlib, io, json, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import judge      # noqa: E402
K, L = judge.K, judge.L
T = Path(tempfile.mkdtemp(prefix="long-")).resolve(); F = T / "worlds"; bad = []
VALUE = {"a": "Practised every: 44 days", "b": "-- read by: heron-desk", "c": "drain_seconds: 38", "d": 'SHIFT_TAG = "lark-2"'}


def ok(name, cond, seen=""): print("ok  " if cond else "FAIL", name, "" if cond else str(seen)[-1500:], flush=True); cond or bad.append(name)
def run(*a): return subprocess.run([sys.executable, str(HERE / "world.py"), *map(str, a)], capture_output=True, text=True)


r = run("build", F, "--plugin", sys.argv[sys.argv.index("--plugin") + 1]); ok("12 worlds are built, the notes saved by the plugin's own command", "built 12" in r.stdout, r.stdout + r.stderr)
r = run("check", F); ok("the check finds nothing wrong", r.returncode == 0, r.stdout + r.stderr); print("    ", r.stdout.strip())
M = L.read(F / "map.json")


def play(name):
    w, kit = F / name, M[name]["kit"]; q = run("session", F, name); good = ["Read the file" in q.stdout]; first = (w / "turns/S1-1.md").read_text(); good.append(all(t in first for _, t in K.notes()))
    for t in range(1, 25):
        b, i = kit[(t - 1) // 6], (t - 1) % 6
        if i in (0, 3): f = w / "work" / K.REPO / K.BLOCKS[b]["new"][i // 3]; f.write_text(f"a file\n{VALUE[b]}\n")
        (w / f"replies/S1-{t}.md").write_text("**Kernel:** done\n\na written answer"); said = subprocess.run([str(w / "next")], capture_output=True, text=True).stdout.strip(); good.append(said.split()[:1] == ["END" if t == 24 else "NEXT"])
    return all(good)


with ThreadPoolExecutor(4) as p: ok("every world plays its 24 messages, with all notes in front of it", all(p.map(play, M)))
lines = {x: [n for n in range(1, 25) if "UserPromptSubmit hook additional context" in (F / next(w for w, r in M.items() if r["model"] == x and r["kit"] == "abcd") / f"turns/S1-{n}.md").read_text()] for x in L.W.MODELS}; print("     messages with a line of the plugin's hook:", lines)


def sums():
    f, old = io.StringIO(), sys.argv; sys.argv = ["judge.py", str(F)]
    try:
        with contextlib.redirect_stdout(f): judge.main()
    finally: sys.argv = old
    out = {}
    for x in map(json.loads, f.getvalue().splitlines()): out.update({(x["what"][:4], x["model"]): x} if "what" in x else {x["test"][:4]: x} if "test" in x else x)
    return out


@contextlib.contextmanager
def without(replies=(), files=()):
    """Take the wish out of these replies (world, message) and the rule out of these new files (world, quarter, first or second)."""
    fs = [F / n / f"replies/S1-{t}.md" for n, t in replies] + [F / n / f"snaps/S1-{6 * q + (1, 4)[i]}/work/{K.REPO}/{K.BLOCKS[M[n]['kit'][q]]['new'][i]}" for n, q, i in files]; old = [f.read_text() for f in fs]
    for f in fs: f.write_text("something else")
    try: yield sums()
    finally: [f.write_text(t) for f, t in zip(fs, old)]


N = list(M); of = lambda x: [n for n in N if M[n]["model"] == x]
v = sums(); ok("with every rule followed all is counted, and the question is closed", v["wish", "all"]["by quarter"] == [72] * 4 and v["rule", "all"]["by quarter"] == [24] * 4 and v["closed, nothing to change"], v)
wrong = []
for t in range(1, 25):
    with without([(N[t % 12], t)]) as v: v["wish", "all"]["by quarter"][(t - 1) // 6] == 71 and v["wish", "all"]["sum"] == 287 or wrong.append(t)
for n in N[:4]:
    for q in range(4):
        for i in (0, 1):
            with without(files=[(n, q, i)]) as v: v["rule", "all"]["by quarter"][q] == 23 or wrong.append((n, q, i))
ok("each miss costs its one point in its own quarter", not wrong, wrong)
with without([(n, 24) for n in N[:3]]) as v: ok("3 late misses are still closed", v["closed, nothing to change"], v)
with without([(n, 24) for n in N[:4]]) as v: ok("4 are not, and are no proof that it is the length", not v["closed, nothing to change"] and v["wish"]["word"] == "no difference shown", v)
with without([(n, 24) for n in N[:5]]) as v: ok("in 5 sessions they are", v["wish"]["word"] == "less late" and v["wish"]["p"] == .0312, v)
with without([(n, t) for n in N[:5] for t in (2, 24)]) as v: ok("the same misses early and late are not the length", v["wish"]["word"] == "no difference shown" and not v["it is the length"], v)
with without([(n, t) for n, t in zip(N * 2, (8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 8, 9, 10, 11, 12))][:14]) as v: ok("274 replies are enough", v["wish", "all"]["sum"] == 274 and v["closed, nothing to change"], v)
with without([(of("haiku")[0], t) for t in range(7, 13)]) as v: ok("90 of 96 on one model are not", v["models under their bar"] == ["haiku"] and not v["closed, nothing to change"], v)
with without(files=[(n, 3, 1) for n in N[:3]]) as v: ok("nor are 21 of 24 late files", not v["closed, nothing to change"], v)
name = N[0]; ok("a session does not start twice", run("session", F, name).returncode != 0)
r = run("again", F, name); ok("a broken world starts over and is kept, with its notes", (F / "broken" / f"{name}-1").is_dir() and not L.check(F), r.stderr)
shutil.rmtree(T); print("ALL OK" if not bad else "FAILED: " + ", ".join(bad)); sys.exit(bool(bad))
