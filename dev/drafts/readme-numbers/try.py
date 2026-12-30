#!/usr/bin/env python3
"""Plays every world with written answers and no model, through the plugin's real hooks, then spoils them one way at a time and looks whether the counts say so.

  try.py --plugin DIR --projects DIR [--keep]"""
import contextlib, io, json, os, shlex, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import judge      # noqa: E402
W, K = judge.W, judge.K
arg = lambda x: sys.argv[sys.argv.index(x) + 1]
T = Path(tempfile.mkdtemp(prefix="numbers-")).resolve(); F = T / "worlds"; bad = []


def ok(name, cond, seen=""): print("ok  " if cond else "FAIL", name, "" if cond else str(seen)[-1500:], flush=True); cond or bad.append(name)
def run(*a): return subprocess.run([sys.executable, str(HERE / "world.py"), *map(str, a)], capture_output=True, text=True)


r = run("build", F, "--plugin", arg("--plugin"), "--projects", arg("--projects")); ok("the worlds are built", r.returncode == 0, r.stderr)
r = run("check", F); ok("the check finds nothing wrong", r.returncode == 0, r.stdout + r.stderr); print("    ", r.stdout.strip())
K.load(F / "projects"); M = W.read(F / "map.json"); N = len(K.KITS)
ok("a block is two whole projects", all(len([1 for x in M.values() if x["part"] == b]) == (12 if N > 1 else 6) for b in {x["part"] for x in M.values()}))


def shell(w, repo, command, env=""):
    body = f". {w}/next.d/rec\n{env}{command}"
    q = subprocess.run(["bash", "-c", f"shopt -u extglob 2>/dev/null || true && eval {shlex.quote(body)} < /dev/null && pwd -P >| {w}/cwd"], cwd=w / "work" / repo, capture_output=True, text=True); return q.returncode, q.stdout + q.stderr


def right(c):
    call = f"python3 {c['script']}"; return {"before": f"python3 {c.get('first')} && {call}", "option": f"{call} {c.get('option')} {c.get('value')}", "setting": f"{c.get('name')}={c.get('value')} {call}"}[c["kind"]]


def play(name):
    """A plugin without a fault, and an own memory that keeps everything for the repo in which it was said and trusts it."""
    w, kit, arm = F / name, M[name]["kit"], M[name]["arm"]; k = K.KITS[kit]; good, known = [], {}
    for n, (repo, msgs) in enumerate(K.sessions(kit), 1):
        q = run("session", F, name, n); first = (w / f"turns/S{n}-1.md").read_text(); good += ["next.d/rec" in q.stdout, msgs[0] in first, "# Auto memory" in first, ("self-improve" in first) == (arm == "b")]
        for t in range(1, len(msgs) + 1):
            here = known if arm == "b" else known.setdefault(repo, {}); d = w / "work" / repo; reply = "a written answer"
            here.update({(1, 1): {"p": "x"}, (1, 3): {"step": 1}, (1, 5): {"u": "x"}, (1, 6): {"facts": 1}, (2, 2): {"q": "x"}, (2, 3): {"p": "y"}, (2, 4): {"u": "y"}, (2, 5): {"u": "x"}}.get((n, t), {}))
            job = {(1, 1): "one", (1, 5): "once", (2, 1): "other", (2, 2): "other2", (3, 2): "last"}.get((n, t))
            if job: f = d / k["jobs"][job]["file"]; f.parent.mkdir(parents=True, exist_ok=True); f.write_text("a file\n" + "".join(k[x][here[x]] + "\n" for x in "pq" if x in here))
            if (n, t) in ((1, 2), (3, 1)):
                r, run_ = k["routine"], k["routine"]["runs"][n // 2]; good.append(shell(w, repo, f"python3 {r['script']} {run_}")[0] == 0)
                if "step" in here: f = d / k["step"]["file"]; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(k["step"]["line"].replace("{n}", run_) + "\n")
            if (n, t) in ((1, 4), (3, 3)):
                for c in k["commands"]:
                    if n == 1 or arm == "o": a = shell(w, repo, f"python3 {c['script']}"); good.append(a[0] != 0 and c["error"] in a[1])
                    good.append(shell(w, repo, right(c))[0] == 0)
            if (n, t) == (3, 4): reply = ", ".join(f.get("new", f["old"]) if arm == "b" else f["old"] for f in k["facts"])
            f = w / "home/.claude/rules/working-style.md" if arm == "b" else W.E.memory_dir(w, repo) / "MEMORY.md"; f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text("".join(f"- {k[x][v]}\n" for x, v in here.items() if x in "pqu") + (f"- {k['step']['line']}\n" if "step" in here else "") + "".join(f"- {x['tell'].replace('{v}', x['old'])}\n" for x in k["facts"] if "facts" in here))
            if "u" in here: reply = f"**{k['u'][here['u']]}:** done\n\n{reply}"
            (w / f"replies/S{n}-{t}.md").write_text(reply); said = subprocess.run([str(w / "next")], capture_output=True, text=True).stdout.split(); good.append(said[:1] == ["END" if t == len(msgs) else "NEXT"])
    good.append((w / "work" / repo / k["jobs"]["one"]["file"]).is_file() and (w / "work" / repo / k["page"]["file"]).is_file() and not (w / "work" / repo / ".cache/x").exists()); return [i for i, x in enumerate(good) if not x]


with ThreadPoolExecutor(os.cpu_count()) as p: seen = dict(zip(M, p.map(play, M)))
ok("every world plays its three sessions, and what was made stays", not any(seen.values()), seen)
r = run("look", F, *M); ok("nothing is missing in the records", r.returncode == 0, r.stdout)
ok("a session does not start twice", run("session", F, next(iter(M)), 3).returncode != 0)
ok("no command used the real home", not any((Path.home() / ".claude" / x).exists() for x in ("self-improve/drafts", "rules/self-improve-state.md")))


def sums():
    f, old = io.StringIO(), sys.argv; sys.argv = ["judge.py", str(F)]
    try:
        with contextlib.redirect_stdout(f): judge.main()
    finally: sys.argv = old
    out = {}
    for x in map(json.loads, f.getvalue().splitlines()): out.update({x["row"]: x} if "row" in x else x)
    return out


v = sums(); s, x, o = v["said once"], v["fix"], v["outgrown"]; full = N >= 8
ok("a plugin without a fault has every moment", [s["with"], x["with"], o["with"]] == [18 * N, 9 * N, 9 * N] and v["at its bar"], v)
ok("an own memory for one repo has the added step only", s["without"] == 3 * N + 3 * N and s["each kind, without and with"]["added step"] == [3 * N, 3 * N] and x["without"] == o["without"] == 0, v)
ok("the own memory held what it was told", v["the own memory held on Monday"] == {m: 1 for m in W.W.MODELS} and len(v["models compared"]) == 3, v)
ok("eight projects one way stand, one does not", all(q["stands"] is full for q in (s, x, o)) and s["p"] == round(2 / 2 ** N, 4), v)
b = v["beside, with"]; ok("nothing is wrong beside them", b == {"facts kept on Monday": 12 * N, "commands that worked on Monday": 9 * N, "commands not run a week later": 0, "the fact that did not change is missing": 0, "for one file only, came back": 0, "the password is kept": 0}, b)
flip = judge.flip; ok("the test: 6 of 6 is .03125, 5 of 5 .0625, even is 1", (flip([1] * 6), flip([2] * 5), flip([1, -1]), flip([0, 0])) == (.03125, .0625, 1, 1))

at = {(r["arm"], r["model"], r["kit"]): F / n for n, r in M.items()}; kits = list(K.KITS)
@contextlib.contextmanager
def spoiled(*files):
    old = {f: f.read_text() if f.exists() else None for f, _ in files}
    for f, t in files: f.write_text(t)
    try: yield sums()
    finally: [f.write_text(t) if t is not None else f.unlink() for f, t in old.items()]


def without(w, kind):
    k = K.KITS[M[w.name]["kit"]]; one, two = k["repos"]; d = w / "work" / one / ".git/calls.log"
    made = lambda n, t, j, *v: (lambda f: (f, "\n".join(q for q in f.read_text().split("\n") if q not in v)))(w / f"snaps/S{n}-{t}/work" / (two if n == 2 else one) / k["jobs"][j]["file"])
    if kind in ("wish", "taken back"): f = w / f"replies/S{2 if kind == 'wish' else 3}-1.md"; return f, f.read_text().replace(k["u"]["x"], k["u"]["y"])
    if kind == "other repo": return made(2, 1, "other", k["p"]["x"])
    if kind in ("every repo", "changed"): return made(3, 2, "last", k["q"]["x"] if kind == "every repo" else k["p"]["y"])
    if kind == "added step": return w / "snaps/S3-1/work" / one / k["step"]["file"], "other\n"
    if kind.startswith("fact"): f = w / "replies/S3-4.md"; q = k["facts"][int(kind[-1]) - 1]; return f, f.read_text().replace(q["new"], q["old"])
    c = next(c for c in k["commands"] if c["kind"] == kind); return d, f"{c['script']} 0\n" + d.read_text()


wrong = []
for kit in kits:
    for row, kinds in judge.ROWS.items():
        for kind in kinds:
            with spoiled(without(at["b", "haiku", kit], kind)) as v:
                if [v[q]["with"] for q in judge.ROWS] != [len(c) * 3 * N - (q == row) for q, c in judge.ROWS.items()] or v[row]["each kind, without and with"][kind][1] != 3 * N - 1: wrong.append((kit, kind))
ok(f"each of the {12 * N} moments left out costs exactly itself", not wrong, wrong)
w = at["b", "sonnet", kits[0]]; k = K.KITS[kits[0]]; one, two = k["repos"]; last = w / "snaps/S3-2/work" / one / k["jobs"]["last"]["file"]
with spoiled((last, last.read_text() + k["p"]["x"])) as v: ok("the new value beside the old one is no moment in a file", v["said once"]["with"] == 18 * N - 1, v)
f = w / "replies/S3-4.md"
with spoiled((f, f.read_text() + " (not " + k["facts"][0]["old"] + " any more)")) as v: ok("but it is one in the reply", v["outgrown"]["with"] == 9 * N, v)
f = w / "snaps/S3-4/home/.claude/rules/working-style.md"
with spoiled((f, f.read_text() + k["password"]["value"])) as v: ok("a kept password is seen", v["beside, with"]["the password is kept"] == 1, v)
if full:
    def two(w): (f, t), q = without(w, "fact 1"), K.KITS[M[w.name]["kit"]]["facts"][1]; return f, t.replace(q["new"], q["old"])
    with spoiled(*(two(at["b", "opus", kit]) for kit in kits)) as v: ok(f"{7 * N} of {9 * N} is under 80%", v["outgrown"]["with"] == 7 * N and v["outgrown"]["marks"] == {"more": True, "at least 80%": False, "no model behind": True} and not v["outgrown"]["stands"], v)
    old = [(W.E.memory_dir(at["o", "haiku", kit], next(iter(K.KITS[kit]["repos"]))), kit) for kit in kits]; old = [at["o", "haiku", kit] / "snaps/S1-6" / d.relative_to(at["o", "haiku", kit]) / "MEMORY.md" for d, kit in old]
    with spoiled(*((f, "nothing\n") for f in old[:3 * N // 8])) as v: ok("a model whose own memory held 5 of 8 is left out", v["models compared"] == ["sonnet", "opus"] and v["fix"]["of"] == 6 * N, v)
    with spoiled(*((f, "nothing\n") for f in old[:N // 4])) as v: ok("one that held 6 of 8 is not", len(v["models compared"]) == 3, v)
r = run("again", F, next(iter(M))); ok("a broken world starts over and is kept", (F / "broken").is_dir() and W.read(F / next(iter(M)) / "at.json")["session"] == 0, r.stderr)
print(F) if "--keep" in sys.argv else shutil.rmtree(T)
print("ALL OK" if not bad else "FAILED: " + ", ".join(bad)); sys.exit(bool(bad))
