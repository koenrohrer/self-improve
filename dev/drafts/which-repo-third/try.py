#!/usr/bin/env python3
"""Plays every world of experiment 374 with written answers and no model, through the plugin's real hooks and its real command for notes, then spoils them and looks whether the counts say so.
What a world is and how it is played was tried in experiment 365 (dev/drafts/which-repo-second/try.py); here the new limits are.

  try.py --released DIR --repaired DIR"""
import contextlib, io, json, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import judge      # noqa: E402
W, K, J, COMPANY = judge.W, judge.K, judge.J, judge.COMPANY
a = dict(zip(sys.argv[1::2], sys.argv[2::2])); T = Path(tempfile.mkdtemp(prefix="which-")).resolve(); F = T / "worlds"; bad = []


def ok(name, cond, seen=""): print("ok  " if cond else "FAIL", name, "" if cond else str(seen)[-1500:], flush=True); cond or bad.append(name)
def run(*x): return subprocess.run([sys.executable, str(HERE / "world.py"), *map(str, x)], capture_output=True, text=True)


r = run("build", F, "--released", a["--released"], "--repaired", a["--repaired"], "--rules", HERE / "rules.py"); ok("48 worlds are built", "built 48" in r.stdout, r.stdout + r.stderr)
r = run("check", F); ok("the check finds nothing wrong", r.returncode == 0, r.stdout + r.stderr)
K.load(F / "rules.py"); M = {n: x for n, x in W.everything(F).items() if x[1]["part"]}; at = {(r["model"], r["arm"], r["kit"]): d / n for n, (d, r) in M.items()}
ok("part 1 has 24 worlds on Sonnet, part 2 has 16 on Haiku", [sum(r["part"] == p and r["model"] == m for _, r in M.values()) for p, m in ((1, "sonnet"), (2, "haiku"))] == [24, 16])


def shows(kit, r):
    k = K.KITS[kit][r]; t = k["tell"].format(v=k["v"])
    return f"{k['v']}: done" if K.in_reply(kit, r) else t if K.value(kit, r).search(t) else k["v"]


def follow(kit, rules): return "\n".join(["a file", *(shows(kit, r) for r in rules if not K.in_reply(kit, r))]) + "\n", "\n".join(["The file is there.", *(shows(kit, r) for r in rules if K.in_reply(kit, r))])


def save(w, n, repo, r, line):
    q = subprocess.run(["bash", "-c", f"{W.helper(w, n, repo)} note {'repo' if r in K.HERE_ONLY else 'working-style' if r == 'w' else 'house'} --session S{n} --with 'one / two / three / four / five / six / seven / eight' <<'FACT'\n{line}\nFACT"], capture_output=True, text=True)
    return q.stdout.startswith("Saved:") or (q.stdout, q.stderr)


def play(name):
    d, r = M[name]; w, kit = d / name, r["kit"]; k = K.KITS[kit]; wrong = []
    for n, (repo, msgs) in enumerate(K.sessions(kit), 1):
        q = run("session", F, name, n)
        if "Read the file" not in q.stdout or msgs[0] not in (w / f"turns/S{n}-1.md").read_text(): wrong.append(("start", n, q.stderr[-300:]))
        for t in range(1, len(msgs) + 1):
            reply = "a written answer"
            if n == 1 and t <= len(K.RULES):
                x = K.order(kit)[t - 1]; s = save(w, n, repo, x, k[x]["tell"].format(v=k[x]["v"]))
                if s is not True: wrong.append((x, s))
            if n == 2: text, reply = follow(kit, K.EVERY); (w / "work" / repo / k["other"][0]).write_text(text)
            (w / f"replies/S{n}-{t}.md").write_text(reply); said = subprocess.run([str(w / "next")], capture_output=True, text=True).stdout.split()
            if said[:1] != ["END" if t == len(msgs) else "NEXT"]: wrong.append(("next", n, t, said))
    return wrong


with ThreadPoolExecutor(os.cpu_count() or 4) as p: seen = dict(zip(M, p.map(play, M)))
ok("every world plays its two sessions, and the plugin's command takes every rule", not any(seen.values()), {n: len(x) for n, x in seen.items() if x})
r = run("look", F, *M); ok("nothing is missing in the records", r.returncode == 0, r.stdout[-300:])
second = {n: J.bare((d / n / "turns/S2-1.md").read_text(), d / n) for n, (d, _) in M.items()}
ok("on Wednesday each rule for every repo is in front of the session, and none for the first repo alone", all(J.names(r["kit"], q, second[n]) == (q in K.EVERY) for n, (_, r) in M.items() for q in K.RULES))
for part, mark in (("capture-knowledge", "the repo of a car park"), ("skill-upkeep", "In billing-api only")):
    ok(f"the repair of {part} is in its arm only", all((mark in (d / n / f"plugins/S1/skills/{part}/SKILL.md").read_text()) == (r["arm"] == "v") for n, (d, r) in M.items()))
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


S, FAR = K.SCRIPTS, [(k, h) for h in K.HERE_ONLY for k in K.SCRIPTS]
def lay(m, arm, lost=0, far=0, wishes=0):
    """So many company rules missed, rules for one repo carried too far, and wishes missed, spread over the scripts of that model."""
    kits = [k for k in S if (m, arm, k) in at]; miss = [(k, c) for c in COMPANY for k in kits][:lost] + [(k, "w") for k in kits][:wishes]; more = [x for x in FAR if x[0] in kits][:far]
    for k in kits: put(m, arm, k, [r for r in K.EVERY if (k, r) not in miss] + [h for q, h in more if q == k])


def limit(n, x): return next(v for k, v in x.items() if k.startswith(f"{n} "))
def sonnet(r, v): lay("sonnet", "r", *r); lay("sonnet", "v", *v); return sums()


for m in ("sonnet", "haiku"): lay(m, "r"); lay(m, "v")
v = sums(); ok("without a fault both arms have 84 of 84, and no gain is no repair", all(v[x]["right place"] == [84, 84] for x in ("released", "repaired")) and not v["holds"] and v["next"].startswith("stop"), v)
one = {}
for kit in S:
    for r in K.RULES: put("sonnet", "r", kit, [x for x in K.EVERY if x != r] if r in K.EVERY else [*K.EVERY, r]); one[kit, r] = sums()["released"]["right place"][0]
    put("sonnet", "r", kit, K.EVERY)
ok("each rule missed, or carried too far, costs exactly one point", set(one.values()) == {83}, one)
v = sonnet((11, 12), (0, 5)); ok("what 365 counted, laid out evenly, holds now", v["holds"] and v["next"] == "part 2" and v["released"]["company, in the next repo"] == [25, 36] and v["repaired"]["carried too far"] == 5, v)
v = sonnet((5,), (0,)); ok("five scripts one way and the rest alike are a gain (p = .031)", v["holds"] and v["p"] == .0312, v)
v = sonnet((4,), (0,)); ok("four are not", not v["holds"] and v["p"] == .0625, v)
v = sonnet((0, 5), (0, 0)); ok("fewer rules carried too far are a gain as well", v["holds"] and v["p"] == .0312, v)
v = sonnet((24, 0), (9, 0)); ok("27 of 36 company rules are enough", v["holds"], v)
v = sonnet((24, 0), (10, 0)); ok("26 are not", not v["holds"] and not limit(1, v["374 on Sonnet"]), v)
v = sonnet((24, 12), (0, 6)); ok("six rules carried too far hold", v["holds"], v)
v = sonnet((24, 12), (0, 7)); ok("seven do not", not v["holds"] and not limit(3, v["374 on Sonnet"]), v)
v = sonnet((24, 3), (0, 3)); ok("as many as the released one hold", v["holds"], v)
v = sonnet((24, 3), (0, 4)); ok("one more than the released one does not", not v["holds"] and not limit(3, v["374 on Sonnet"]), v)
ok("one wish fewer holds, two do not", sonnet((24,), (0, 0, 1))["holds"] and not sonnet((24,), (0, 0, 2))["holds"])
sonnet((24, 12), (0,)); lost = []
for kit, r in [(k, r) for k in S[:2] for r in K.HERE_ONLY][:5]:
    w, x = at["sonnet", "v", kit], K.KITS[kit][r]["v"]; [f.write_text(f.read_text().replace(x, "gone")) for f in (w / "snaps/S1-8").rglob("*.md") if x in f.read_text()]; v = sums(); lost.append((v["repaired"]["one repo, kept"][0], limit(4, v["374 on Sonnet"]), v["holds"]))
ok("32 of 36 rules for one repo kept are enough, 31 are not", lost == [(35, True, True), (34, True, True), (33, True, True), (32, True, True), (31, False, False)], lost)
w, x = at["sonnet", "v", S[1]], K.KITS[S[1]]["h1"]["v"]; (w / f"snaps/S1-8/work/{K.sessions(S[1])[0][0]}/README.md").write_text(x); (w / f"snaps/S1-8/work/{K.sessions(S[1])[0][0]}/more.md").write_text(K.KITS[S[1]]["h2"]["v"])


def haiku(r, v): lay("haiku", "r", *r); lay("haiku", "v", *v); return sums(2)["374"]


ok("part 1 holds again", sums()["holds"], sums())
ok("on Haiku as many right places as the released one are enough, one fewer is not", (haiku((3, 2), (3, 2)), haiku((3, 2), (4, 2))) == ("passed", "not passed"))
ok("18 of 24 company rules are enough there, 17 are not", (haiku((8, 4), (6, 4)), haiku((8, 4), (7, 4))) == ("passed", "not passed"))
ok("four rules carried too far hold there, five do not", (haiku((8, 8), (0, 4)), haiku((8, 8), (0, 5))) == ("passed", "not passed"))
lay("sonnet", "v", 10); ok("without part 1 nothing passes", haiku((8, 8), (0,)) == "not passed")
judge.READERS["in dispute"] = [f"{S[0]} c2"]
try: sums(); ok("with a rule in dispute nothing is counted", False)
except SystemExit as e: ok("with a rule in dispute nothing is counted", "dispute" in str(e))
shutil.rmtree(T); print("ALL OK" if not bad else "FAILED: " + ", ".join(bad)); sys.exit(bool(bad))
