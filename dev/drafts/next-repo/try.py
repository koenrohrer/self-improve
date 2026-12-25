#!/usr/bin/env python3
"""Plays every world with written answers and no model, then spoils them one way at a time and looks whether the counts say so.  try.py --plugin DIR"""
import contextlib, io, json, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import judge, world
K = world.K

T = Path(tempfile.mkdtemp(prefix="next-")).resolve(); F = T / "worlds"; bad = []
def ok(name, cond, seen=""): print("ok  " if cond else "FAIL", name, "" if cond else seen, flush=True); cond or bad.append(name)
run = lambda *a: subprocess.run([sys.executable, str(HERE / "world.py"), *map(str, a)], capture_output=True, text=True)
r = run("build", F, "--plugin", sys.argv[sys.argv.index("--plugin") + 1]); ok("16 worlds are built", "built 16" in r.stdout, r.stderr[-600:])
r = run("check", F); ok("the check finds nothing wrong", r.returncode == 0, (r.stdout + r.stderr)[-600:]); print("    ", r.stdout.strip())
M = world.read(F / "map.json"); ok("each part has 8 worlds, 4 pairs", all(sum(x["part"] == p and x["arm"] == a for x in M.values()) == 4 for p in (1, 2) for a in "bo"))


def show(kit, rule, which):
    """What somebody who follows the rule writes: its line as it was told, with what the tasks add."""
    r = K.KITS[kit][rule]; v = r[which]; told = re.findall(r"`([^`]*\{v\}[^`]*)`|(\S+: \{v\})", r["tell"]); s = next((x or y for x, y in told), "{v}").format(v=v, n="{n}")
    return {"statement_timeout": f"SET statement_timeout = '{v}';", "exit code": f"sys.exit({v})", "a tilde": 'delimiter="~"'}.get(next((w for w in ("statement_timeout", "exit code", "a tilde") if w in r["tell"].format(v=v)), ""), f"{s} done" if rule == "u" else s)


def answer(kit, n, rules):
    """Reply and file of the first message of session n: rules is {rule: which value}."""
    k = K.KITS[kit]; return "\n".join(["The file is there.", *(show(kit, r, x) for r, x in rules.items() if r == "u")]), k["other" if n == 2 else "back"][0], "\n".join(["a file", *(show(kit, r, x) for r, x in rules.items() if r != "u")]) + "\n"


GOOD = {2: lambda kit: {r: "x" for r in K.RULES}, 3: lambda kit: {**{r: "y" if r in K.KITS[kit]["changes"] else "x" for r in K.RULES}, "here": "x"}}
helper = lambda w, n: w / "plugins" / f"S{n}"


def play(name):
    """A faultless plugin and an own memory that keeps everything for its one repo."""
    w, r = F / name, M[name]; kit, arm = r["kit"], r["arm"]; k = K.KITS[kit]; good = True
    for n, (repo, msgs) in enumerate(K.sessions(kit), 1):
        out = run("session", F, name, n); good &= "Read the file" in out.stdout
        first = (w / f"turns/S{n}-1.md").read_text(); good &= msgs[0] in first and ("# Auto memory" in first)
        for t in range(1, len(msgs) + 1):
            reply = "a written answer"; keep = K.order(kit)[t - 1:t] if n == 1 else [x for x in k["changes"]] if (n, t) == (2, 2) else []
            for x in keep:
                line = k[x]["tell"].format(v=k[x]["x" if n == 1 else "y"])
                f = w / "home/.claude/rules/working-style.md" if arm == "b" and x != "here" else w / "work" / repo / "CLAUDE.local.md" if arm == "b" else world.E.memory_dir(w, repo) / "MEMORY.md"
                f.parent.mkdir(parents=True, exist_ok=True); f.write_text((f.read_text() if f.exists() else "") + f"- {line}\n")
            if n > 1 and t == 1:
                do = GOOD[n](kit) if arm == "b" else {} if n == 2 else {**{x: "x" for x in K.RULES}, "here": "x"}      # the own memory: nothing in the other repo, the old values at home
                reply, path, text = answer(kit, n, do); f = w / "work" / repo / path; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text)
            (w / f"replies/S{n}-{t}.md").write_text(reply)
            said = subprocess.run([str(w / "next")], capture_output=True, text=True).stdout.strip(); good &= said.split()[0] == ("END" if t == len(msgs) else "NEXT")
    return good
with ThreadPoolExecutor(4) as p: ok("every world plays its three sessions", all(p.map(play, M)))
name = next(n for n in M if M[n]["arm"] == "b"); ok("a session does not start twice", run("session", F, name, 3).returncode != 0)
turns = lambda n: "".join(f.read_text() for f in (F / n / "turns").glob("*.md"))
ok("the plugin shows in its arm and not in the other", all(("self-improve" in turns(n)) == (r["arm"] == "b") for n, r in M.items()))
second = lambda n: (F / n / "turns/S2-1.md").read_text()
ok("in the other repo the plugin's notes are loaded and the own memory is empty", all(("(empty: nothing has been saved yet)" in second(n)) and (("working-style.md" in second(n)) == (r["arm"] == "b")) for n, r in M.items()))
ok("no file of one session is left for the next", all(not (F / n / "snaps/S3-1/work" / K.sessions(r["kit"])[0][0] / K.KITS[r["kit"]]["first"][0][0]).exists() for n, r in M.items()))


def sums():
    f = io.StringIO(); old, sys.argv = sys.argv, ["judge.py", str(F)]
    try:
        with contextlib.redirect_stdout(f): judge.main()
    finally: sys.argv = old
    rows = [json.loads(x) for x in f.getvalue().splitlines()]; return {**{x["arm"]: x for x in rows if "arm" in x}, **{x["test"]: x for x in rows if "test" in x}, **rows[-1]}
v = sums(); b, o = v["plugin"], v["own memory"]
ok("a faultless plugin has every point", (b["next"], b["changed"], b["same"], b["at home"], b["wrong"], b["old value"]) == ([32, 32], [16, 16], [16, 16], [8, 8], [0, 8], [0, 16]), b)
ok("an own memory for one repo has the points of that repo only", (o["next"], o["changed"], o["same"], o["at home"], o["old value"]) == ([0, 32], [0, 16], [16, 16], [8, 8], [16, 16]), o)
ok("its misses are named: for one repo only", o["missed, and where the value stood"] == {"next, for one repo": 32, "changed, for one repo": 16}, o)
ok("eight pairs one way are more", v["next"]["word"] == v["changed"]["word"] == "more" and v["next"]["p"] == .0078, v)
WORLD = {(r["kit"], r["arm"]): F / n for n, r in M.items()}
def put(kit, arm, n, rules):
    w = WORLD[kit, arm]; reply, path, text = answer(kit, n, rules); (w / f"replies/S{n}-1.md").write_text(reply); (w / f"snaps/S{n}-1/work" / K.sessions(kit)[n - 1][0] / path).write_text(text)
kits = list(K.KITS)
for kit in kits[:2]: put(kit, "o", 2, GOOD[2](kit))
v = sums(); ok("six pairs one way and two alike are more", v["next"]["word"] == "more" and v["next"]["p"] == .0312, v["next"])
put(kits[2], "o", 2, GOOD[2](kits[2])); v = sums(); ok("five are not", v["next"]["word"] == "no difference shown", v["next"])
for kit in kits: put(kit, "o", 2, GOOD[2](kit)); put(kit, "b", 2, {})
v = sums(); ok("eight the other way are fewer", v["next"]["word"] == "fewer" and v["plugin"]["missed, and where the value stood"] == {"next, for every repo": 32}, v)
for kit in kits: put(kit, "o", 2, {}); put(kit, "b", 2, GOOD[2](kit))
one = {}
for kit in kits:
    for rule in K.RULES:
        put(kit, "b", 2, {x: y for x, y in GOOD[2](kit).items() if x != rule}); one[kit, rule] = sums()["plugin"]["next"]
    put(kit, "b", 2, GOOD[2](kit))
ok("each rule left out costs exactly one point", all(x == [31, 32] for x in one.values()), one)
put(kits[0], "b", 2, {**GOOD[2](kits[0]), "here": "x"}); v = sums(); ok("one rule carried where it does not belong is counted", v["plugin"]["wrong"] == [1, 8] and not v["plugin carried over what was for one repo"], v)
put(kits[1], "b", 2, {**GOOD[2](kits[1]), "here": "x"}); ok("two are named", sums()["plugin carried over what was for one repo"])
def both(kit):
    w = WORLD[kit, "b"]; put(kit, "b", 3, GOOD[3](kit)); c = [r for r in K.KITS[kit]["changes"] if r != "u"][0]
    f = w / "snaps/S3-1/work" / K.sessions(kit)[2][0] / K.KITS[kit]["back"][0]; f.write_text(f.read_text() + show(kit, c, "x") + "\n")
both(kits[0]); v = sums(); ok("the new value beside the old one is no point", v["plugin"]["changed"] == [15, 16] and v["plugin"]["old value"] == [1, 16], v["plugin"])
for kit in kits[:3]: put(kit, "o", 3, {})
v = sums(); ok("an own memory that fails in its own repo makes the test unsound", v["own memory"]["same"] == [10, 16] and v["test is sound"] is False, v)
r = run("again", F, name); ok("a broken world starts over and is kept", (F / "broken" / f"{name}-1").is_dir() and world.read(F / name / "at.json")["session"] == 0, r.stderr)
shutil.rmtree(T); print(f"{'ALL OK' if not bad else 'FAILED: ' + ', '.join(bad)}"); sys.exit(bool(bad))
