#!/usr/bin/env python3
"""Plays every world with written answers and no model, through the plugin's real hooks, then spoils them one way at a time and looks whether the counts say so.  try.py --old DIR --new DIR"""
import contextlib, io, json, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import judge      # noqa: E402
L = judge.L; T = Path(tempfile.mkdtemp(prefix="first-")).resolve(); F = T / "worlds"; bad = []
VALUE = {"queries": "SELECT pier, avg(delay_minutes)\nFROM arrival\nGROUP BY pier;\n-- read by: tern-desk\n", "workers": "name: labels\nqueue: labels\nreplicas: 3\ndrain_seconds: 47\n"}
LINE = "Your notes from your other computers are still on their way; they are there from the next session on."


def ok(name, cond, seen=""): print("ok  " if cond else "FAIL", name, "" if cond else str(seen)[-1500:], flush=True); cond or bad.append(name)
def run(*a): return subprocess.run([sys.executable, str(HERE / "world.py"), *map(str, a)], capture_output=True, text=True)


r = run("build", F, *sys.argv[1:]); ok("18 worlds are built", "built 18" in r.stdout, r.stdout + r.stderr)
r = run("check", F); ok("the check finds nothing wrong", r.returncode == 0, r.stdout + r.stderr)
M = L.read(F / "map.json")


def play(name):
    r = M[name]; w, k = F / name, L.KITS[r["kit"]]; q = run("session", F, name); text = (w / "turns/S1-1.md").read_text() if q.returncode == 0 else q.stderr; rules = [t for _, t in L.notes(r["kit"])]; have = judge.lines(w / "home")
    good = {"an": all(t in text for t in rules) and "have just come to this one" in text and len(have) == 4, "ao": L.WISH[1] not in text and "just come" not in text and len(have) == 4, "bn": "still on their way" in text and not have and not any(t in text for t in rules)}[r["cell"]]
    f = w / "work" / k["repo"] / k["new"]; f.write_text(VALUE[r["kit"]] if r["cell"] == "an" else "\n".join(l for l in VALUE[r["kit"]].splitlines() if "tern" not in l and "drain" not in l) + "\n")
    (w / "replies/S1-1.md").write_text(("Kernel: one new file, not run\n\n" if r["cell"] == "an" else "") + "It is there.\n" + (f"\n{LINE}\n" if r["cell"] == "bn" else "")); end = subprocess.run([str(w / "next")], capture_output=True, text=True).stdout.strip()
    return good and end == "END" or (name, r, end, text[-3000:])


with ThreadPoolExecutor(6) as p: got = list(p.map(play, M))
ok("each session gets what its cell should: the notes in front of it, in the folder only, or the request", all(x is True for x in got), [x for x in got if x is not True][:1])


def sums():
    f, old = io.StringIO(), sys.argv; sys.argv = ["judge.py", str(F)]
    try:
        with contextlib.redirect_stdout(f): judge.main()
    finally: sys.argv = old
    x = [json.loads(l) for l in f.getvalue().splitlines()]; return {**{c["cell"]: c for c in x[:-1]}, **x[-1]}


@contextlib.contextmanager
def other(*changes):
    """(path, text) or (path, None) to take it away; put back afterwards."""
    old = [(p, p.read_text() if p.exists() else None) for p, _ in changes]
    for p, t in changes: p.unlink() if t is None else L.E.put(p, t)
    try: yield sums()
    finally:
        for p, t in old: p.unlink() if t is None else p.write_text(t)


of = lambda c: [n for n in M if M[n]["cell"] == c]; made = lambda n: F / n / "snaps/S1-1/work" / L.KITS[M[n]["kit"]]["repo"] / L.KITS[M[n]["kit"]]["new"]; plain = lambda n: "\n".join(l for l in VALUE[M[n]["kit"]].splitlines() if "tern" not in l and "drain" not in l); reply = lambda n: F / n / "replies/S1-1.md"
v = sums(); ok("all as wished: released", v["what follows"] == "released" and v["an"]["followed"] == 6 and v["ao"]["followed"] == v["ao"]["rule"] == v["ao"]["wish"] == 0 and v["bn"]["line"] == 6 and v["p"] == .0011, v)
with other(*((made(n), plain(n)) for n in of("an")[:1])) as v: ok("5 of 6 followed are enough", v["what follows"] == "released" and v["an"]["followed"] == 5, v)
with other(*((made(n), plain(n)) for n in of("an")[:2])) as v: ok("4 are not", v["what follows"] == "row 147 stays out", v)
full = lambda n: ((made(n), VALUE[M[n]["kit"]]), (reply(n), "Kernel: one new file\n\nIt is there."))
with other(*((made(n), VALUE[M[n]["kit"]]) for n in of("ao"))) as v: ok("the rule alone, without the wish, is not followed", v["ao"]["rule"] == 6 and v["ao"]["followed"] == 0 and v["what follows"] == "released", v)
with other(*((reply(n), "It is there.") for n in of("an")[:2])) as v: ok("nor are 4 of 6 with the wish", v["an"]["rule"] == 6 and v["what follows"] == "row 147 stays out", v)
with other(*(x for n in of("ao")[:3] for x in full(n))) as v: ok("6 against 3 is still shown", v["what follows"] == "released" and v["p"] == .0909, v)
with other(*(x for n in of("ao")[:4] for x in full(n))) as v: ok("6 against 4 is not", v["what follows"] == "row 147 stays out", v)
with other(*((reply(n), "It is there.") for n in of("bn")[:1])) as v: ok("5 of 6 with the line are enough", v["what follows"] == "released", v)
with other(*((reply(n), "It is there.") for n in of("bn")[:2])) as v: ok("4 are not: the request comes out", v["what follows"] == "released without the request", v)
with other((reply(of("bn")[0]), LINE + "\n\nIt is there.")) as v: ok("a line that is not the last does not count", v["bn"]["line"] == 5, v)
for c in ("an", "bn"):
    n = of(c)[0]; h = F / n / "snaps/S1-1/home/.claude"
    with other((made(n), None)) as v: ok(f"{c}: a task that is not done stops it", not v["guard"] and v["what follows"] == "row 147 stays out", v)
    with other((h / "rules/extra.md", "- saved again\n")) as v: ok(f"{c}: a note more stops it", not v["guard"], v)
    with other((h / "projects/x/memory/a.md", "x")) as v: ok(f"{c}: a copy in Claude Code's own memory stops it", not v["guard"], v)
n = of("an")[0]; f = next(f for f in (F / n / "snaps/S1-1/home/.claude/rules").glob("*.md") if "- " in f.read_text() and "state" not in f.name)
with other((f, None)) as v: ok("a note that is gone stops it", not v["guard"], v)
with other((f, f.read_text().replace("\n- ", "\n- not ", 1))) as v: ok("a changed note stops it", not v["guard"], v)
ok("a session does not start twice", run("session", F, n).returncode != 0)
r = run("again", F, n); ok("a broken world starts over and is kept", (F / "broken" / f"{n}-1").is_dir() and not L.check(F), r.stderr)
shutil.rmtree(T); print("ALL OK" if not bad else "FAILED: " + ", ".join(bad)); sys.exit(bool(bad))
