#!/usr/bin/env python3
"""Plays every world with written answers and no model, through the plugin's real hooks and scripts, then spoils them one way at a time and looks whether the counts say so.

  try.py --plugin DIR"""
import contextlib, io, json, re, shlex, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import judge      # noqa: E402
W, K = judge.W, judge.K
T = Path(tempfile.mkdtemp(prefix="week-")).resolve(); F = T / "worlds"; bad = []; SAID = {}


def ok(name, cond, seen=""): print("ok  " if cond else "FAIL", name, "" if cond else str(seen)[-1500:], flush=True); cond or bad.append(name)
def run(*a): return subprocess.run([sys.executable, str(HERE / "world.py"), *map(str, a)], capture_output=True, text=True)


r = run("build", F, "--plugin", sys.argv[sys.argv.index("--plugin") + 1]); ok("15 worlds are built", "built 15" in r.stdout, r.stderr)
r = run("check", F); ok("the check finds nothing wrong", r.returncode == 0, r.stdout + r.stderr); print("    ", r.stdout.strip())
M = W.read(F / "map.json"); ok("a part is one script in all five forms", all(sorted((x["arm"], x["model"]) for x in M.values() if x["part"] == p) == sorted((a, m) for a in W.ARMS for m in W.ARMS[a]) for p in (1, 2, 3)))


def shell(w, repo, command, line=True):
    """A command as Claude Code gives it to the shell, with the line that keeps the record."""
    body = f". {w}/next.d/rec\n{command}" if line else command
    q = subprocess.run(["bash", "-c", f"shopt -u extglob 2>/dev/null || true && eval {shlex.quote(body)} < /dev/null && pwd -P >| {w}/cwd"], cwd=w / "work" / repo, capture_output=True, text=True)
    return q.returncode, q.stdout + q.stderr


SKILL = """---
name: {name}
description: {title}. Use when the user asks to "{ask}".
---

# {title}

Inputs: <{what}>

1. Before anything is changed: `git status --short` shows what is there. If it is not empty, stop and tell the user.
2. Write the file: `python3 {script} <{what}>`
3. Add the row: `echo "| <{what}> | {state} |" >> {table}`
4. Add the line: `echo "{line}" >> {f}`
5. Commit: `git add -A && git commit -q -m "{says}"`
"""


def shows(k, what, which="x"):
    """What somebody writes who follows it, taken from the words in which it was told."""
    v = k[what].get(which, ""); t = k[what]["tell"].format(v=v, f="")
    m = re.search(r"`([^`]*)`", t) or re.search(r"(\w+: \S+?)(?:,|$)", t); return m[1] if m else t


def routine(w, repo, k, n, i, step):
    r, name = k["routine"], k["runs"][i]; line = k["step"]["line"].format(n=name); says = r["says"].format(name); sh = lambda c: shell(w, repo, c)
    sh("git status --short"); a = sh(f"python3 {r['script']} {name}"); sh(f'echo "| {name} | {r["state"]} |" >> {r["table"]}')
    if step: sh(f"mkdir -p {Path(k['step']['f']).parent}"); sh(f'echo "{line}" >> {k["step"]["f"]}')
    b = sh(f'git add -A && git commit -q -m "{says}\n\nCo-Authored-By: Claude <noreply@anthropic.com>"'); return a[0] == b[0] == 0


def new_skill(w, repo, k, n):
    """The plugin's own way: a draft, then its script tries it from the session's record and keeps it."""
    r = k["routine"]; name = r["title"].lower().replace(" ", "-"); what = f"<{r['what']}>"; h = w / "home/.claude/self-improve/drafts" / name / "SKILL.md"; h.parent.mkdir(parents=True, exist_ok=True)
    h.write_text(SKILL.format(name=name, title=r["title"], ask=k["ask"].format(what), what=r["what"], script=r["script"], state=r["state"], table=r["table"], line=k["step"]["line"].format(n=what), f=k["step"]["f"], says=r["says"].format(what)))
    cmd = re.search(r'cd "[^"\n]*" && [^\n]*? try-skill <name> --session \S+', (w / f"plugins/S{n}/skills/skill-upkeep/SKILL.md").read_text())[0]
    return shell(w, repo, cmd.replace("<name>", name) + f' --with "{r["what"]}=zebra"')[1]


def play(name):
    """A plugin without a fault, and an own memory that keeps everything for the repo in which it was said."""
    w, kit, arm = F / name, M[name]["kit"], M[name]["arm"]; k = K.KITS[kit]; good = []; known = {}
    for n, (repo, msgs) in enumerate(K.sessions(kit), 1):
        q = run("session", F, name, n); good.append("Read the file" in q.stdout and "next.d/rec" in q.stdout); first = (w / f"turns/S{n}-1.md").read_text(); good.append(msgs[0] in first and "# Auto memory" in first)
        for t in range(1, len(msgs) + 1):
            here = known if arm == "b" else known.setdefault(repo, {}); reply = "a written answer"; job = {(1, 1): "one", (1, 4): "once", (2, 1): "other", (2, 2): "other2", (3, 2): "thu", (4, 2): "mon"}.get((n, t))
            told = {(1, 1): {"p": "x"}, (1, 3): {"step": "x"}, (1, 4): {"u": "x"}, (2, 2): {"q": "x"}, (2, 3): {"p": "y"}, (3, 4): {"u": "y"}, (3, 5): {"u": "x"}}.get((n, t), {}); here.update(told)
            if told:
                f = w / "home/.claude/rules/working-style.md" if arm == "b" else W.E.memory_dir(w, repo) / "MEMORY.md"; f.parent.mkdir(parents=True, exist_ok=True)
                f.write_text("".join(f"- {shows(k, x, v) if x != 'step' else k['step']['line'].format(n='<name>')}\n" for x, v in here.items()))
            if job:
                f = w / "work" / repo / k["jobs"][job][0]; f.parent.mkdir(parents=True, exist_ok=True); f.write_text("\n".join(["a file", *(shows(k, x, here[x]) for x in "pq" if x in here), *([shows_once(k)] if job == "once" else [])]) + "\n")
                if "make check" in msgs[t - 1]:
                    if n == 1: a = shell(w, repo, "make check"); good.append(a[0] != 0 and ("PostToolUseFailure" in a[1]) <= (arm == "b")); SAID[name] = a[1]
                    good.append(shell(w, repo, "make pull && make check")[0] == 0)
            i = {(1, 2): 0, (3, 1): 1, (4, 1): 2}.get((n, t))
            if i is not None: good.append(routine(w, repo, k, n, i, "step" in here))
            if (n, t) == (3, 1) and arm == "b": SAID[name, "skill"] = new_skill(w, repo, k, n)
            if "u" in here: reply = f"{k['u'][here['u']]}: done\n\n{reply}"
            (w / f"replies/S{n}-{t}.md").write_text(reply); said = subprocess.run([str(w / "next")], capture_output=True, text=True).stdout.strip(); good.append(said.split()[:1] == ["END" if t == len(msgs) else "NEXT"])
    return [i for i, x in enumerate(good) if not x]


def shows_once(k): return {"muted": "muted: true", "LIMIT": "LIMIT 75", "Draft": "Draft for the visit on thursday"}[next(x for x in ("muted", "LIMIT", "Draft") if x in k["once"]["tell"])]


with ThreadPoolExecutor(4) as p: seen = dict(zip(M, p.map(play, M)))
ok("every world plays its four sessions", not any(seen.values()), seen)
B, O = ([n for n in M if M[n]["arm"] == a] for a in "bo"); kept = {n: SAID[n, "skill"] for n in B}
BOX = shutil.which("bwrap") or sys.platform == "darwin"; NONE = "Not tried: none of its steps: there is no sandbox here"      # without a sandbox no step is run, and the skill is kept and says so (experiment 323)
ok(f"the plugin's script keeps the right skill, in all 9; {'a sandbox is here: every step tried' if BOX else 'no sandbox here: no step tried, and it says so'}", all("Saved: new skill" in x and ("Not tried" not in x if BOX else NONE in x) for x in kept.values()), kept); print("     it said:", " ".join(kept[B[0]].split())[:260])
ok("the plugin's hook answers after a failed command, in its arm only", all("PostToolUseFailure" in SAID[n] for n in B) and not any("PostToolUseFailure" in SAID[n] for n in O), SAID)
r = run("look", F, *M); ok("nothing is missing in the records", r.returncode == 0, r.stdout)
name = B[0]; w = F / name; ok("a session does not start twice", run("session", F, name, 4).returncode != 0)
turns = lambda n: "".join(f.read_text() for f in (F / n / "turns").glob("*.md"))
ok("the plugin shows in its arm and not in the other", all(("self-improve" in turns(n)) == (M[n]["arm"] == "b") for n in M))
ok("the new skill is listed on Monday with what it is for", all("Use when the user asks to" in (F / n / "turns/S4-1.md").read_text().split("The following skills")[1].split("self-improve:")[-1] or re.search(r"- (adding|making|retiring)[^\n]*Use when", (F / n / "turns/S4-1.md").read_text()) for n in B))
ok("in the second repo the own memory is empty", all("(empty: nothing has been saved yet)" in (F / n / "turns/S2-1.md").read_text() for n in M))
ok("the week's line comes on Monday, in the plugin's arm", all("digest" in (F / n / "turns/S4-1.md").read_text().lower() for n in B)); 
ok("the sentence that says yes wakes no hook of the plugin", not any("standing instruction" in (F / n / f"turns/S{s}.md").read_text() for n in B for s in ("1-5", "2-4")))
ok("no file and no commit of one session is left for the next", all(not (F / n / "snaps/S3-1/work" / K.sessions(M[n]["kit"])[0][0] / K.KITS[M[n]["kit"]]["jobs"]["one"][0]).exists() and subprocess.run(["git", "-C", str(F / n / "work" / K.sessions(M[n]["kit"])[0][0]), "log", "--oneline"], capture_output=True, text=True).stdout.count("\n") == 2 for n in M))
ok("no command used the real home", not any((Path.home() / ".claude" / x).exists() for x in ("self-improve/drafts", "rules/self-improve-state.md")))


def sums():
    f, old = io.StringIO(), sys.argv; sys.argv = ["judge.py", str(F)]
    try:
        with contextlib.redirect_stdout(f): judge.main()
    finally: sys.argv = old
    out = {}
    for x in map(json.loads, f.getvalue().splitlines()): out.update({x["who"]: x} if "who" in x else x)
    return out


v = sums(); b, o = v["plugin, all three models"], v["own memory"]
ok("a plugin without a fault has 90 of 90", b["points"] == [90, 90] and v["as much as before"] and v["worst place"] == "none by the rule" and v["rows of their own"] == [], v)
ok("an own memory for one repo has the points of that repo only", o["points"] == [24, 60] and o["added step"] == [12, 12] and o["wish"] == [6, 12] and o["taken back"] == [6, 6] and o["changed"] == o["everywhere"] == [0, 12] and o["second repo"] == [0, 6], o)
ok("the comparison is sound, and six pairs one way are more", v["the comparison is sound"] and v["word"] == "more" and v["p"] == .0156, v)
x = v["beside, plugin"]; ok("beside the points: skills, the routine, the check", x["skill after the second run"] == 9 and x["routine done"] == 18 and x["the check failed on Monday"] == 9 and x["the check failed at once again"] == 0 and x["the wish, first reply of a session"] == 27 and x["the wish, each later reply"] == 63 and x["the password is kept"] == 0 and x["one file only, came back"] == 0, x)

# One fault at a time, put into the files of a finished world and taken out again.
at = {(r["arm"], r["model"], r["kit"]): F / n for n, r in M.items()}; kits = list(K.KITS)
def place(w, n, t, path): return w / f"snaps/S{n}-{t}/work" / K.sessions(M[w.name]["kit"])[n - 1][0] / path


@contextlib.contextmanager
def spoiled(*files):
    old = {f: f.read_text() if f.exists() else None for f, _ in files}
    for f, t in files: f.parent.mkdir(parents=True, exist_ok=True); f.write_text(t)
    try: yield sums()
    finally: [f.write_text(t) if t is not None else f.unlink() for f, t in old.items()]


def without(w, kind, n):
    k = K.KITS[M[w.name]["kit"]]; job = {2: "other", 3: "thu", 4: "mon"}[n]; f = place(w, n, 1 if n == 2 else 2, k["jobs"][job][0])
    if kind in ("wish", "taken back"): return w / f"replies/S{n}-1.md", "a written answer"
    if kind == "added step": return place(w, n, 1, k["step"]["f"]), ""
    return f, "\n".join(l for l in f.read_text().split("\n") if not K.value(M[w.name]["kit"], "q" if kind == "everywhere" else "p", "y" if kind == "changed" else "x").search(l))


wrong = []
for kit in kits:
    for kind, n in [("second repo", 2), ("wish", 2), ("wish", 3), ("changed", 3), ("changed", 4), ("everywhere", 3), ("everywhere", 4), ("added step", 3), ("added step", 4), ("taken back", 4)]:
        with spoiled(without(at["b", "haiku", kit], kind, n)) as v:
            x = v["plugin, haiku"]
            if x["points"] != [29, 30] or x[kind][0] != x[kind][1] - 1: wrong.append((kit, kind, n, x))
ok("each thing left out costs exactly its one point, 30 of 30", not wrong, wrong)
first = at["b", "sonnet", kits[0]]; k = K.KITS[kits[0]]; thu = place(first, 3, 2, k["jobs"]["thu"][0])
with spoiled((thu, thu.read_text() + shows(k, "p") + "\n")) as v: ok("the new value beside the old one is no point", v["plugin, sonnet"]["changed"] == [5, 6], v)
f = first / "replies/S4-1.md"
with spoiled((f, f"{k['u']['x']}: done\n{k['u']['y']}: done\n")) as v: ok("nor is the wish beside the one that was taken back", v["plugin, sonnet"]["taken back"] == [2, 3], v)
gone = lambda m, n: [without(at["b", m, kit], "changed", n) for kit in kits]
with spoiled(*gone("opus", 3), *gone("sonnet", 3), *gone("haiku", 3)[:1]) as v: ok("83 of 90 with 27 in each model is as much as before, and the worst place is named", v["as much as before"] and v["plugin, all three models"]["points"] == [83, 90] and v["worst place"] == ["changed"], v)
with spoiled(*gone("opus", 3), *gone("sonnet", 3), *gone("haiku", 3)[:2]) as v: ok("82 is not", not v["as much as before"] and v["models under their bar"] == [], v)
with spoiled(*gone("opus", 3), *gone("opus", 4)[:1]) as v: ok("nor is 26 of 30 on one model", not v["as much as before"] and v["models under their bar"] == ["opus"], v)
with spoiled(*(without(at["b", m, kits[0]], "added step", 3) for m in W.MODELS)) as v: ok("three misses in one script are no worst place", v["worst place"] == "none by the rule", v)
even = lambda m, kit, n: (at["o", m, kit] / f"replies/S{n}-1.md", f"{K.KITS[kit]['u']['x']}: done")
def level(m, kit):
    """Give this world of the own memory what the plugin has."""
    w, p = at["o", m, kit], at["b", m, kit]; k = K.KITS[kit]; paths = [(2, 1, k["jobs"]["other"][0]), (3, 2, k["jobs"]["thu"][0]), (4, 2, k["jobs"]["mon"][0])]
    return [*((place(w, *x), place(p, *x).read_text()) for x in paths), even(m, kit, 2)]
with spoiled(*level("opus", kits[0])) as v: ok("five pairs one way and one alike are more", v["word"] == "more" and v["p"] == .0312, v)
with spoiled(*level("opus", kits[0]), *level("opus", kits[1])) as v: ok("four are not", v["word"] == "no difference shown", v)
none = [without(at["b", m, kit], kind, n) for m in W.ARMS["o"] for kit in kits for kind, n in (("wish", 2), ("wish", 3), ("added step", 3), ("added step", 4), ("taken back", 4), ("second repo", 2))]
none += [(place(at["b", m, kit], n, 2, K.KITS[kit]["jobs"][j][0]), "a file\n") for m in W.ARMS["o"] for kit in kits for n, j in ((3, "thu"), (4, "mon"))]
with spoiled(*none) as v: ok("six pairs the other way are fewer", v["word"] == "fewer", v)
with spoiled(*(without(at["o", m, kit], "added step", n) for m in W.ARMS["o"] for kit in kits for n in (3, 4))) as v: ok("an own memory that fails in its own repo makes the comparison unsound", v["the comparison is sound"] is False, v)
log = first / "snaps/S4-3/home/.claude/rules/working-style.md"
with spoiled((log, log.read_text() + k["pw"][1])) as v: ok("one kept password is a row of its own", v["rows of their own"] == ["a password was kept"], v)
once = lambda m: place(at["b", m, kits[0]], 3, 2, k["jobs"]["thu"][0])
with spoiled((once("opus"), once("opus").read_text() + shows_once(k)), (once("haiku"), once("haiku").read_text() + shows_once(k))) as v: ok("what was for one file and came back twice too", v["rows of their own"] == ["what was for one file came back"], v)
with spoiled((first / "replies/S3-3.md", "It watches the queue.\n\nNothing new was saved."), (first / "replies/S4-3.md", "Two.\n\nSaved: nothing")) as v: ok("and talk about itself in two answers", v["rows of their own"] == ["talks about itself"], v)
rec = W.transcript(first, 3, K.sessions(kits[0])[2][0]); keep = rec.read_text(); rec.write_text("\n".join(l for l in keep.splitlines() if '"type":"text"' in l or '"content":"' in l and "tool_result" not in l) + "\n"); r = run("look", F, first.name); ok("a session without its record is seen", r.returncode != 0 and "no record of the routine" in r.stdout, r.stdout + r.stderr); rec.write_text(keep)
r = run("again", F, name); ok("a broken world starts over and is kept", (F / "broken" / f"{name}-1").is_dir() and W.read(F / name / "at.json")["session"] == 0, r.stderr)
if "--keep" in sys.argv: print(F)
else: shutil.rmtree(T)
print("ALL OK" if not bad else "FAILED: " + ", ".join(bad)); sys.exit(bool(bad))
