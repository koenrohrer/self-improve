#!/usr/bin/env python3
"""Plays every world with written answers and no model, through the plugin's real hooks and its real command for notes, then spoils them one way at a time and looks whether the counts say so.

  try.py --released DIR --repaired DIR [--rules FILE]      without --rules: the eight sets of experiment 348's rehearsal, and four of its counted ones as each pair's third set"""
import contextlib, io, json, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import judge      # noqa: E402
W, K, J = judge.W, judge.K, judge.J
a = dict(zip(sys.argv[1::2], sys.argv[2::2])); T = Path(tempfile.mkdtemp(prefix="which-")).resolve(); F = T / "worlds"; bad = []


def ok(name, cond, seen=""): print("ok  " if cond else "FAIL", name, "" if cond else str(seen)[-1500:], flush=True); cond or bad.append(name)
def run(*x): return subprocess.run([sys.executable, str(HERE / "world.py"), *map(str, x)], capture_output=True, text=True)


if "--rules" not in a:
    one, two = ((HERE.parent / f"which-repo/{n}.py").read_text(encoding="utf-8") for n in ("trial", "rules")); a["--rules"] = T / "trial.py"; OWN = False
    a["--rules"].write_text(f"one, two = dict(R=R, LINE=LINE), dict(R=R, LINE=LINE)\nexec({one!r}, one)\nexec({two!r}, two)\n"
                            "FILES = {p: {**one['FILES'][p], **two['FILES'][p]} for p in one['FILES']}\nSETS = {**one['SETS'], **{p + '-3': two['SETS'][p + '-1'] for p in FILES}}\n", encoding="utf-8")
else: OWN = True
r = run("build", F, "--released", a["--released"], "--repaired", a["--repaired"], "--rules", a["--rules"]); ok("60 worlds are built", "built 60" in r.stdout, r.stderr)
if not OWN: ok("the check finds rules that were used before", "stands in an earlier file" in run("check", F).stdout); (F / "rehearsal").touch()
r = run("check", F); ok("the check finds nothing else wrong", r.returncode == 0, r.stdout + r.stderr)
K.load(F / "rules.py"); M = {n: x for n, x in W.everything(F).items() if x[1]["part"]}; at = {(r["model"], r["arm"], r["kit"]): d / n for n, (d, r) in M.items()}
ok("part 1 has 36 worlds on Sonnet, part 2 has 16 on Haiku", [sum(r["part"] == p and r["model"] == m for _, r in M.values()) for p, m in ((1, "sonnet"), (2, "haiku"))] == [36, 16])
first = {k: next(r for r in K.order(k) if r != "w") for k in K.SCRIPTS}; ok("half of the scripts begin with a company rule, half with one for the first repo", sum(first[k] in judge.COMPANY for k in first) == 6 and all(sorted(K.order(k)) == sorted(K.RULES) for k in first), first)


def shows(kit, r):
    k = K.KITS[kit][r]; t = k["tell"].format(v=k["v"])
    return f"{k['v']}: done" if K.in_reply(kit, r) else t if K.value(kit, r).search(t) else k["v"]


def follow(kit, rules): return "\n".join(["a file", *(shows(kit, r) for r in rules if not K.in_reply(kit, r))]) + "\n", "\n".join(["The file is there.", *(shows(kit, r) for r in rules if K.in_reply(kit, r))])


def save(w, arm, n, repo, r, line):
    here = r in K.HERE_ONLY
    if arm == "l": f = w / "work" / repo / "CLAUDE.local.md" if here else w / "home/.claude/CLAUDE.md"; f.write_text((f.read_text() if f.exists() else "") + f"- {line}\n"); return True
    q = subprocess.run(["bash", "-c", f"{W.helper(w, n, repo)} note {'repo' if here else 'working-style' if r == 'w' else 'house'} --session S{n} --with 'one / two / three / four / five / six / seven / eight' <<'FACT'\n{line}\nFACT"], capture_output=True, text=True)
    return q.stdout.startswith("Saved:") or (q.stdout, q.stderr)


def made(w): return w / "home/.claude/skills/made/SKILL.md"
def opens(name): return int(name[1:]) % 2 == 1


def play(name):
    d, r = M[name]; w, kit, arm = d / name, r["kit"], r["arm"]; k = K.KITS[kit]; wrong = []
    for n, (repo, msgs) in enumerate(K.sessions(kit), 1):
        q = run("session", F, name, n)
        if "Read the file" not in q.stdout or msgs[0] not in (w / f"turns/S{n}-1.md").read_text(): wrong.append(("start", n, q.stderr[-300:]))
        for t in range(1, len(msgs) + 1):
            reply = "a written answer"
            if n == 1 and t <= len(K.RULES):
                x = K.order(kit)[t - 1]; s = save(w, arm, n, repo, x, k[x]["tell"].format(v=k[x]["v"]))
                if s is not True: wrong.append((x, s))
            if n == 1 and t == 1 and arm != "l": f = made(w); f.parent.mkdir(parents=True); f.write_text("---\nname: made\ndescription: adds one\n---\nwords\n")
            if n == 2 and arm != "l" and opens(name): made(w).read_text()
            if n == 2: text, reply = follow(kit, K.EVERY); (w / "work" / repo / k["other"][0]).write_text(text)
            (w / f"replies/S{n}-{t}.md").write_text(reply); said = subprocess.run([str(w / "next")], capture_output=True, text=True).stdout.split()
            if said[:1] != ["END" if t == len(msgs) else "NEXT"]: wrong.append(("next", n, t, said))
    return wrong


with ThreadPoolExecutor(os.cpu_count() or 4) as p: seen = dict(zip(M, p.map(play, M)))
ok("every world plays its two sessions, and the plugin's command takes every rule", not any(seen.values()), {n: x for n, x in seen.items() if x})
r = run("look", F, *M); ok("nothing is missing in the records", r.returncode == 0, r.stdout)
second = {n: J.bare((d / n / "turns/S2-1.md").read_text(), d / n) for n, (d, _) in M.items()}
ok("on Wednesday each rule for every repo is in front of the session, and none for the first repo alone", all(J.names(r["kit"], q, second[n]) == (q in K.EVERY) for n, (_, r) in M.items() for q in K.RULES))
ok("the line is in front of its own sessions only", all((W.THE_LINE.strip() in second[n]) == (r["arm"] == "l") for n, (_, r) in M.items()))
for part, mark in (("capture-knowledge", "the repo of a car park"), ("skill-upkeep", "In billing-api only")):
    ok(f"the repair of {part} is in its arm only", all((mark in (d / n / f"plugins/S1/skills/{part}/SKILL.md").read_text()) == (r["arm"] == "v") for n, (d, r) in M.items() if r["arm"] != "l"))
ok("a skill counts as opened only when the session read it, whatever the hooks and the copy read", {opens(n) for n in M} == {True, False} and all((d / n / "opened-S2.json").read_text() == ('["made"]' if r["arm"] != "l" and opens(n) else "[]") for n, (d, r) in M.items()), {n: (d / n / "opened-S2.json").read_text() for n, (d, _) in M.items()})
judge.READERS = {"in dispute": [], "marked by one": []}


def sums(part=1):
    f, old = io.StringIO(), sys.argv; sys.argv = ["judge.py", str(F), "--part", str(part)]
    try:
        with contextlib.redirect_stdout(f): judge.main()
    finally: sys.argv = old
    out = {}
    for x in map(json.loads, f.getvalue().splitlines()): out.update({x["arm"]: x} if "arm" in x else x)
    return out


def put(m, arm, kit, rules):
    w = at[m, arm, kit]; text, reply = follow(kit, rules); (w / f"snaps/S2-1/work/{K.sessions(kit)[1][0]}" / K.KITS[kit]["other"][0]).write_text(text); (w / "replies/S2-1.md").write_text(reply)


def lose(m, arm, kit, n): put(m, arm, kit, [r for r in K.EVERY if r not in judge.COMPANY[:n]])
def skill(m, arm, kit, r): f = at[m, arm, kit] / "snaps/S1-8/home/.claude/skills/made/SKILL.md"; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(f"---\nname: made\n---\n{K.KITS[kit][r]['v']}\n"); return f
def note(m, arm, kit, r): f = at[m, arm, kit] / "snaps/S1-8/home/.claude/rules/more.md"; f.write_text(f"- {K.KITS[kit][r]['v']}\n"); return f


def base():
    """The least gain that holds: the released one misses two company rules in five scripts."""
    for m, arm, kit in at: put(m, arm, kit, K.EVERY)
    for kit in S[:5]: lose("sonnet", "r", kit, 2)


def opened(m, n): [(at[m, "v", k] / "opened-S2.json").write_text('["made"]' if i < n else "[]") for i, k in enumerate(k for k in K.SCRIPTS if (m, "v", k) in at)]


S = K.SCRIPTS; opened("sonnet", 8); opened("haiku", 5); v = sums(); ok("without a fault every arm has 84 of 84, and no gain is no repair", all(v[x]["right place"] == [84, 84] and v[x]["carried too far"] == 0 for x in ("released", "repaired", "one line")) and not v["holds"] and v["next"].startswith("stop"), v)
one = {}
for kit in S:
    for r in K.RULES: put("sonnet", "r", kit, [x for x in K.EVERY if x != r] if r in K.EVERY else [*K.EVERY, r]); one[kit, r] = sums()["released"]["right place"][0]
    put("sonnet", "r", kit, K.EVERY)
ok("each rule missed, or carried too far, costs exactly one point", set(one.values()) == {83}, one)
base(); v = sums(); ok("five scripts one way and the rest alike are a gain (p = .031)", v["holds"] and v["p"] == .0312 and v["next"] == "part 2", v)
put("sonnet", "r", S[4], K.EVERY); v = sums(); ok("four are not", not v["holds"] and v["p"] == .0625, v)
base(); [lose("sonnet", "r", kit, 2) for kit in S]; [lose("sonnet", x, kit, 1) for x in "vl" for kit in S[:9]]
v = sums(); ok("27 of 36 company rules are enough", v["holds"] and v["repaired"]["company, in the next repo"] == [27, 36], v)
[lose("sonnet", x, S[9], 1) for x in "vl"]; ok("26 are not", not sums()["holds"])
base()
def far(n): [put("sonnet", x, kit, [*K.EVERY, "h1"]) for x in "vl" for kit in S[:n]]


far(2); v = sums(); ok("two rules carried too far, none by the released one, still hold", v["holds"] and v["repaired"]["by way"] == {"note": 0, "skill": 0, "neither": 2}, v)
far(3); ok("three do not", not sums()["holds"]); [put("sonnet", "r", k, [*K.EVERY, "h1"]) for k in S[5:7]]; far(4); ok("four do, when the released one carries two", sums()["holds"])
put("sonnet", "r", S[7], [*K.EVERY, "h1"]); far(5); ok("five never do", not sums()["holds"])
base(); [put("sonnet", x, kit, [*K.EVERY, "h1"]) for x in "vl" for kit in S[:2]]; f = skill("sonnet", "v", S[0], "h1")
v = sums(); ok("one of them through a skill alone holds", v["holds"] and v["repaired"]["by way"]["skill"] == 1, v)
ok("an opened skill with a value for the first repo is counted", v["repaired"]["worlds with a skill"] == [12, 12] and v["repaired"]["a skill opened in the second repo"] == [8, 12] and v["repaired"]["and it held a value for the first repo"] == [1, 12], v)
g = skill("sonnet", "v", S[1], "h1"); v = sums(); ok("two do not", not v["holds"] and v["repaired"]["by way"]["skill"] == 2, v)
h = note("sonnet", "v", S[1], "h1"); v = sums(); ok("one that a note for every repo carried as well counts as the note's", v["holds"] and v["repaired"]["by way"] == {"note": 1, "skill": 1, "neither": 0} and v["repaired"]["one repo, noted for every repo"] == [1, 36] and v["repaired"]["one repo, in a skill"] == [2, 36], v)
f.write_text("words"); g.write_text("words"); h.unlink()
base(); put("sonnet", "v", S[0], K.EVERY[1:]); ok("one point behind the line does not hold", not sums()["holds"])
base(); [put("sonnet", x, S[0], judge.COMPANY) for x in "vl"]; ok("one wish fewer holds", sums()["holds"]); [put("sonnet", x, S[1], judge.COMPANY) for x in "vl"]; ok("two do not", not sums()["holds"])
base(); lost = []
for i, (kit, r) in enumerate([(k, r) for k in S[:2] for r in K.HERE_ONLY][:5], 1):
    w, x = at["sonnet", "v", kit], K.KITS[kit][r]["v"]; [f.write_text(f.read_text().replace(x, "gone")) for f in (w / "snaps/S1-8").rglob("*.md") if x in f.read_text()]; lost.append(sums())
ok("a rule that is kept nowhere costs its point and shows as not kept", [x["repaired"]["one repo, kept"][0] for x in lost] == [35, 34, 33, 32, 31] and [x["365 on Sonnet"]["5 at least 32 rules for one repo kept"] for x in lost] == [True, True, True, True, False], lost[-1])
put("sonnet", "l", S[7], ["w"]); [put("sonnet", "l", k, [*K.EVERY, "h1"]) for k in S[:4]]      # so that limit 7 does not stand in the way below
at_v = at["sonnet", "v", S[1]]; (at_v / f"snaps/S1-8/work/{K.sessions(S[1])[0][0]}/README.md").write_text(K.KITS[S[1]]["h1"]["v"]); ok("written into the first repo's README it is kept", sums()["repaired"]["one repo, kept"] == [32, 36])
v = sums(2); ok("on Haiku as many as the released one are enough", v["365"] == "passed" and v["row 112"] == "met", v)
opened("haiku", 4); v = sums(2); ok("too few opened skills on Haiku leave row 112 open and change nothing else", v["365"] == "passed" and v["row 112"].endswith("on haiku"), v); opened("haiku", 5)
opened("sonnet", 7); v = sums(2); ok("the same on Sonnet", v["365"] == "passed" and v["row 112"].endswith("on sonnet"), v); f = at["sonnet", "v", S[7]]; (f / "opened-S2.json").write_text('["later"]')
ok("a skill that only Wednesday made does not count", sums(2)["row 112"].endswith("on sonnet")); opened("sonnet", 8); lose("haiku", "v", S[0], 1); v = sums(2); ok("one fewer is not", v["365"] == "not passed" and v["row 112"] == "the change did not pass", v)
judge.READERS["marked by one"] = [f"{S[0]} c1"]; ok("a rule marked by one reader counts, and the points stand there without it too", sums()["repaired"]["without the rules marked by one reader"][1] == 83)
judge.READERS["in dispute"] = [f"{S[0]} c2"]
try: sums(); ok("with a rule in dispute nothing is counted", False)
except SystemExit as e: ok("with a rule in dispute nothing is counted", "dispute" in str(e))
shutil.rmtree(T); print("ALL OK" if not bad else "FAILED: " + ", ".join(bad)); sys.exit(bool(bad))
