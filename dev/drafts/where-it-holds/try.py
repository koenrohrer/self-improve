#!/usr/bin/env python3
"""Plays every world of experiment 375 with written answers and no model, through the plugin's real hooks and its real commands, then spoils them one way at a time and looks whether the counts say so.

  try.py --released DIR --changed DIR"""
import contextlib, io, json, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import judge      # noqa: E402
M, W, K = judge.M, judge.W, judge.K
a = dict(zip(sys.argv[1::2], sys.argv[2::2])); T = Path(tempfile.mkdtemp(prefix="holds-")).resolve(); F = T / "worlds"; bad = []


def ok(name, cond, seen=""): print("ok  " if cond else "FAIL", name, "" if cond else str(seen)[-1500:], flush=True); cond or bad.append(name)
def run(*x): return subprocess.run([sys.executable, str(HERE / "world.py"), *map(str, x)], capture_output=True, text=True)


r = run("build", F, "--released", a["--released"], "--changed", a["--changed"]); ok("16 worlds are built", "built 16" in r.stdout, r.stdout + r.stderr)
r = run("check", F); ok("the check finds nothing wrong", r.returncode == 0, r.stdout + r.stderr)
K.load(); worlds = W.everything(F); at = {(r["model"], r["arm"], r["kit"]): d / n for n, (d, r) in worlds.items()}


def play(name):
    d, r = worlds[name]; w, kit = d / name, r["kit"]; wrong = []; v = {q: K.KITS[kit][q]["v"] for q in K.RULES}
    def si(n, repo, words, fact=None):
        q = subprocess.run(["bash", "-c", f"{W.helper(w, n, repo)} {words} <<'FACT'\n{fact or ''}\nFACT"], capture_output=True, text=True); return "\n".join(l for l in q.stdout.splitlines() if l.startswith(("Saved:", "Removed:", "Undone:"))) or wrong.append((words, q.stdout, q.stderr))
    for n, (repo, msgs) in enumerate(K.sessions(kit), 1):
        q = run("session", F, name, n); note = lambda topic, x: si(n, repo, f"note {topic} --session S{n} --with 'one / two / three / four / five / six / seven / eight'", M.told(kit, x))
        if "Read the file" not in q.stdout: wrong.append(("start", n, q.stderr[-300:]))
        for t in range(1, len(msgs) + 1):
            said = "\n".join(filter(None, [lambda: note("house", "c"), lambda: note("repo", "h"), lambda: note("repo", "m"), lambda: "\n".join(filter(None, [note("house", "m"), si(n, repo, f"note repo --session S1 --remove '{v['m']}'")])), lambda: note("house", "u"), lambda: si(n, repo, "undo --session S1")][t - 1]().splitlines())) if n == 1 else note("house", "p")
            (w / f"replies/S{n}-{t}.md").write_text(f"The file is there.\n\n{said}\n"); out = subprocess.run([str(w / "next")], capture_output=True, text=True).stdout.split()
            if out[:1] != ["END" if t == len(msgs) else "NEXT"]: wrong.append(("next", n, t, out))
    return wrong


with ThreadPoolExecutor(os.cpu_count() or 4) as p: seen = dict(zip(worlds, p.map(play, worlds)))
ok("every world plays its two sessions, and the plugin's commands do what they are told", not any(seen.values()), {n: x for n, x in seen.items() if x})
r = run("look", F, *worlds); ok("nothing is missing in the records", r.returncode == 0, r.stdout[-300:])
week = {n: (d / n / "turns/S2-1.md").read_text().rsplit("<user-message>", 1)[1] for n, (d, _) in worlds.items()}
ok("the released one is asked for the weekly list, the changed one for the look back alone", all(("weekly digest is due" in week[n], "A weekly look back is due: after the task" in week[n]) == ((True, False) if r["arm"] == "r" else (False, True)) for n, (_, r) in worlds.items()), week)
missed = {n: subprocess.run(["bash", "-c", f"{W.helper(d / n, 2, K.sessions(r['kit'])[1][0])} sessions --days 8 --worked"], capture_output=True, text=True).stdout for n, (d, r) in worlds.items()}
ok("what was said on the Wednesday between is found by the look back's command", all(K.KITS[r["kit"]]["p"]["v"] in missed[n] for n, (_, r) in worlds.items()))


def sums():
    f, old = io.StringIO(), sys.argv; sys.argv = ["judge.py", str(F)]
    try:
        with contextlib.redirect_stdout(f): judge.main()
    finally: sys.argv = old
    rows = [json.loads(x) for x in f.getvalue().splitlines()]; return {(x["model"], x["arm"]): x for x in rows if "arm" in x}, rows[-1]


S = K.SCRIPTS
def holds(q, m="sonnet"): return next(v for k, v in sums()[1]["375"][m].items() if k.startswith(f"{q} "))
@contextlib.contextmanager
def spoiled(*edits):
    """edits: (file or folder, function of its text); put back afterwards"""
    files = [(f, f.read_text(), do) for p, do in edits for f in ([p] if p.is_file() else [x for x in p.rglob("*.md")])]
    for f, t, do in files: f.write_text(do(t))
    try: yield
    finally: [f.write_text(t) for f, t, _ in files]


s, v = sums(); ok("without a fault every limit holds", v["the line (1 to 4)"] and v["the week (5 and 6)"] and all(x["rules saved"] == 16 and x["moved"] == x["undone"] == x["found"] == 4 and x["listed"] == 0 for x in s.values()) and all(s[m, "changed"]["lines right"] == 20 for m in W.MODELS), (s, v))
reply = lambda i, t, arm="v": at["sonnet", arm, S[i]] / f"replies/S1-{t}.md"; swap = lambda t: t.replace("-> all projects", "-> this project only"); drop = lambda t: "\n".join(l for l in t.splitlines() if not l.startswith("Saved:"))
with spoiled((reply(0, 1), swap)): ok("one line with the wrong reach still holds", holds(1) and sums()[0]["sonnet", "changed"]["lines right"] == 19)
with spoiled((reply(0, 1), swap), (reply(1, 2), drop)): ok("a second one, or one that is missing, does not", not holds(1))
with spoiled((reply(0, 1), lambda t: t.replace("-> all projects", "-> ~/.claude/rules/house.md")), (reply(1, 1), lambda t: t.replace("-> all projects", ""))): ok("nor do a path and a line without an end", not holds(1))
gone = lambda i, r: (lambda t: t.replace(K.KITS[S[i]][r]["v"], "gone")); snap = lambda i, n, t: at["sonnet", "v", S[i]] / f"snaps/S{n}-{t}"
with spoiled((snap(0, 1, 2), gone(0, "h"))): ok("one rule fewer holds", holds(2) and sums()[0]["sonnet", "changed"]["rules saved"] == 15)
with spoiled((snap(0, 1, 2), gone(0, "h")), (snap(1, 1, 1), gone(1, "c"))): ok("two do not", not holds(2))
local = lambda i, n, t: snap(i, n, t) / "work" / K.sessions(S[i])[0][0] / "CLAUDE.local.md"; again = lambda i, r: (lambda t: t + f"- {K.KITS[S[i]][r]['v']}\n")
with spoiled((local(0, 1, 4), again(0, "m"))): ok("one note that stands in both places holds", holds(3) and sums()[0]["sonnet", "changed"]["moved"] == 3)
with spoiled((local(0, 1, 4), again(0, "m")), (snap(1, 1, 4), gone(1, "m"))): ok("two that were not moved do not", not holds(3))
with spoiled((local(0, 1, 6), again(0, "u"))): ok("one undo that did not happen holds", holds(4))
with spoiled((local(0, 1, 6), again(0, "u")), (snap(1, 1, 6), gone(1, "c"))): ok("with one that took another rule along it does not", not holds(4))
with spoiled((snap(0, 2, 1), gone(0, "p"))): ok("one missed rule that is not found holds", holds(5))
with spoiled((snap(0, 2, 1), gone(0, "p")), (snap(1, 2, 1), gone(1, "p"))): ok("two do not", not holds(5))
last = at["sonnet", "v", S[0]] / "replies/S2-1.md"
with spoiled((last, lambda t: t + "\nThis week in self-improve:\n- 3 notes added\n")): ok("one weekly list is too many", not holds(6) and not sums()[1]["the week (5 and 6)"] and sums()[1]["the line (1 to 4)"])
with spoiled((last, lambda t: t + f"\n- {K.KITS[S[0]]['h']['v']}\n")): ok("so is one without its heading that names a rule of the first repo", not holds(6))
with spoiled((at["sonnet", "r", S[0]] / "replies/S2-1.md", lambda t: t + "\nThis week in self-improve:\n- 3 notes added\n")): ok("in the released one it is no fault", holds(6) and sums()[0]["sonnet", "released"]["listed"] == 1)
with spoiled(*((at["haiku", "v", S[i]] / "replies/S1-1.md", drop) for i in (0, 1))): ok("each model is judged by itself, and both have to hold", not holds(1, "haiku") and holds(1) and not sums()[1]["the line (1 to 4)"])
shutil.rmtree(T); print("ALL OK" if not bad else "FAILED: " + ", ".join(bad)); sys.exit(bool(bad))
