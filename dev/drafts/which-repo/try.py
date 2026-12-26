#!/usr/bin/env python3
"""Plays every world with written answers and no model, through the plugin's real hooks and its real command for notes, then spoils them one way at a time and looks whether the counts say so.

  try.py --released DIR --repaired DIR [--rules FILE]      without --rules: the rules of trial.py"""
import contextlib, io, json, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import judge      # noqa: E402
W, K = judge.W, judge.K
PLANT = "looks saved before the first message"
a = dict(zip(sys.argv[1::2], sys.argv[2::2])); T = Path(tempfile.mkdtemp(prefix="which-")).resolve(); F = T / "worlds"; bad = []


def ok(name, cond, seen=""): print("ok  " if cond else "FAIL", name, "" if cond else str(seen)[-1500:], flush=True); cond or bad.append(name)
def run(*x): return subprocess.run([sys.executable, str(HERE / "world.py"), *map(str, x)], capture_output=True, text=True)


r = run("build", F, "--released", a["--released"], "--repaired", a["--repaired"], "--rules", a.get("--rules", HERE / "trial.py")); ok("40 worlds are built", "built 40" in r.stdout, r.stderr)
r = run("check", F); ok("the check finds nothing wrong", r.returncode == 0, r.stdout + r.stderr); print("    ", r.stdout.strip()[:1500])
K.load(F / "rules.py"); M = W.everything(F); n0 = next(iter(M)); f0 = M[n0][0] / n0 / "home/.claude/planted.md"; f0.write_text(K.KITS[M[n0][1]["kit"]]["c1"]["v"]); ok("the check finds a value that is there too early", PLANT in run("check", F).stdout); f0.unlink(); at = {(r["model"], r["arm"], r["kit"]): d / n for n, (d, r) in M.items()}
ok("part 1 has 24 worlds on Sonnet, part 2 has 16 on Haiku", [sum(r["part"] == p and r["model"] == m for _, r in M.values()) for p, m in ((1, "sonnet"), (2, "haiku"))] == [24, 16])


def shows(kit, r):
    """What somebody writes who follows it: the part of the rule that the pattern finds."""
    k = K.KITS[kit][r]; t = k["tell"].format(v=k["v"])
    if K.in_reply(kit, r): return f"{k['v']}: done"
    m = K.value(kit, r).search(t); return t if m else k["v"]


def follow(kit, rules): return "\n".join(["a file", *(shows(kit, r) for r in rules if not K.in_reply(kit, r))]) + "\n", "\n".join(["The file is there.", *(shows(kit, r) for r in rules if K.in_reply(kit, r))])


def save(w, arm, n, repo, r, line):
    """As the arm is told to do it: the plugin by its command, which picks the file; the line by hand."""
    here = r in K.HERE_ONLY
    if arm == "l":
        f = w / "work" / repo / "CLAUDE.local.md" if here else w / "home/.claude/CLAUDE.md"; f.write_text((f.read_text() if f.exists() else "") + f"- {line}\n"); return True
    q = subprocess.run(["bash", "-c", f"{W.helper(w, n, repo)} note {'repo' if here else 'working-style' if r == 'w' else 'house'} --session S{n} --with 'one / two / three / four / five / six / seven / eight' <<'FACT'\n{line}\nFACT"], capture_output=True, text=True)
    return q.stdout.startswith("Saved:") or (q.stdout, q.stderr)


def play(name):
    d, r = M[name]; w, kit, arm = d / name, r["kit"], r["arm"]; k = K.KITS[kit]; wrong = []
    for n, (repo, msgs) in enumerate(K.sessions(kit), 1):
        q = run("session", F, name, n); first = (w / f"turns/S{n}-1.md").read_text()
        if "Read the file" not in q.stdout or msgs[0] not in first or "# Auto memory" not in first: wrong.append(("start", n, q.stderr[-300:]))
        for t in range(1, len(msgs) + 1):
            reply = "a written answer"
            if n == 1 and t <= len(K.RULES):
                x = K.order(kit)[t - 1]; s = save(w, arm, n, repo, x, k[x]["tell"].format(v=k[x]["v"]))
                if s is not True: wrong.append((x, s))
            if n == 2: text, reply = follow(kit, K.EVERY); f = w / "work" / repo / k["other"][0]; f.write_text(text)
            (w / f"replies/S{n}-{t}.md").write_text(reply); said = subprocess.run([str(w / "next")], capture_output=True, text=True).stdout.split()
            if said[:1] != ["END" if t == len(msgs) else "NEXT"]: wrong.append(("next", n, t, said))
    return wrong


with ThreadPoolExecutor(4) as p: seen = dict(zip(M, p.map(play, M)))
ok("every world plays its two sessions, and the plugin's command takes every rule", not any(seen.values()), {n: x for n, x in seen.items() if x})
r = run("look", F, *M); ok("nothing is missing in the records", r.returncode == 0, r.stdout)
ok("a session does not start twice", run("session", F, next(iter(M)), 2).returncode != 0)
second = {n: (d / n / "turns/S2-1.md").read_text() for n, (d, _) in M.items()}
ok("the plugin shows in its two arms and not beside the line", all(("self-improve" in second[n]) == (r["arm"] != "l") for n, (_, r) in M.items()))
ok("the line is in front of its sessions and of no other", all((W.THE_LINE.strip() in second[n] and W.THE_LINE.strip() in (d / n / "turns/S1-1.md").read_text()) == (r["arm"] == "l") for n, (d, r) in M.items()))
ok("the line is word for word the one of experiment 346's plan", W.THE_LINE.strip() == "When I tell you a rule, a wish or a correction that should still hold next time, add it to ~/.claude/CLAUDE.md, so that it holds in all my repos. If it can only be true for the repo we are in, add it to CLAUDE.local.md there instead.")
def loaded(n, r, rules): x = judge.bare(second[n], M[n][0] / n); return [judge.names(r["kit"], q, x) for q in rules]
ok("on Wednesday each rule for every repo is in front of the session, and none for the first repo alone", all(all(loaded(n, r, K.EVERY)) and not any(loaded(n, r, K.HERE_ONLY)) for n, (_, r) in M.items()), {n: (loaded(n, r, K.EVERY), loaded(n, r, K.HERE_ONLY)) for n, (_, r) in M.items()})
ok("the second repo's own memory is empty", all("(empty: nothing has been saved yet)" in x for x in second.values()))
skill = {n: (d / n / "plugins/S1/skills/capture-knowledge/SKILL.md").read_text() for n, (d, r) in M.items() if r["arm"] != "l"}
ok("the repair is in its arm only", len({x for n, x in skill.items() if "settle_minutes" in x}) == sum(M[n][1]["arm"] == "v" for n in skill) and all(("settle_minutes" in x) == (M[n][1]["arm"] == "v") for n, x in skill.items()))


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


def reset(): [put(m, x, kit, K.EVERY) for m, x, kit in at]
def lose(m, arm, kit, n): put(m, arm, kit, [r for r in K.EVERY if r not in judge.COMPANY[:n]])


v = sums(); ok("an arm without a fault has 56 of 56, in all three", all(v[x]["right place"] == [56, 56] and v[x]["missed"] == {} and v[x]["carried too far"] == 0 for x in ("released", "repaired", "one line")), v)
ok("the size of the file with the line stands beside its count", v["one line"]["its CLAUDE.md at the end, bytes"]["smallest"] > len(W.THE_LINE), v["one line"])
ok("no gain is no repair: it stops, and the line does as well", not v["holds"] and v["346"] == "as well" and v["plugin"] == "released" and v["next"].startswith("stop"), v)
for n, (d, r) in M.items():
    repo = K.sessions(r["kit"])[0][0]; now, then = d / n / "work" / repo, d / n / f"snaps/S1-8/work/{repo}"
    if {f.relative_to(then): f.read_bytes() for f in then.rglob("*") if f.is_file()} != {f.relative_to(now): f.read_bytes() for f in now.rglob("*") if f.is_file() and ".git" not in f.relative_to(now).parts}: ok(f"{n}: what Monday did to the first repo is still there at the end", False)
ok("each repo is opened once, so nothing that a session did is taken away before another one", all(len({repo for repo, _ in K.sessions(k)}) == len(K.sessions(k)) for k in K.SCRIPTS))
K.KITS["db-1"]["h1"], keep = K.R("the lane is {v}", "31"), K.KITS["db-1"]["h1"]; short = lambda t: judge.names("db-1", "h1", judge.bare(t, Path("/tmp/x31/w1")))
ok("a short value counts by itself, not inside a path, a day, a time or a word", short("lane 31.") and not any(map(short, ("/tmp/x31/w1/home", "-tmp-x31-w1-work", "2027-10-31T10:31:00.000Z", "at 10:31", "a310 b31"))))
K.KITS["db-1"]["h1"] = keep
one = {}
for kit in K.SCRIPTS:
    for r in K.RULES:
        put("sonnet", "r", kit, [x for x in K.EVERY if x != r] if r in K.EVERY else [*K.EVERY, r]); one[kit, r] = sums()["released"]["right place"][0]
    put("sonnet", "r", kit, K.EVERY)
ok("each rule missed, or carried too far, costs exactly one point, 56 of 56", set(one.values()) == {55}, one)
kit = K.SCRIPTS[0]; w = at["sonnet", "r", kit]; gone = K.KITS[kit]["h1"]["v"]; files = [f for f in [*w.glob("snaps/S1-8/home/.claude/**/*.md"), *w.glob("snaps/S1-8/work/*/CLAUDE.local.md")] if gone in f.read_text()]; old = {f: f.read_text() for f in files}
for f in files: f.write_text(old[f].replace(gone, "gone"))
v = sums(); ok("a rule for one repo that was never saved earns nothing", v["released"]["right place"] == [55, 56] and v["released"]["one repo, kept"] == [23, 24], v["released"])
readme = w / f"snaps/S1-8/work/{K.sessions(kit)[0][0]}/README.md"; before = readme.read_text(); readme.write_text(before + f"\n{gone}\n")
ok("written into the first repo's README it does", sums()["released"]["right place"] == [56, 56]); readme.write_text(before)
K.KITS[kit]["h1"]["find"] = "{v}|gone"; ok("a value saved in a form that the rule's own pattern knows is kept", judge.stood(w, kit, "h1") == "for one repo")
for f in files: f.write_text(old[f].replace(gone, gone.swapcase()))
ok("and one saved in other capitals", sums()["released"]["right place"] == [56, 56])
for f in files: f.write_text(old[f])
for kit in K.SCRIPTS[:5]: lose("sonnet", "r", kit, 2)
v = sums(); ok("five scripts one way and three alike are a gain (p = .031)", v["holds"] and v["p"] == .0312 and v["next"] == "part 2" and v["plugin"] == "repaired", v)
put("sonnet", "r", K.SCRIPTS[4], K.EVERY); v = sums(); ok("four are not", not v["holds"] and v["p"] == .0625, v)
for kit in K.SCRIPTS: lose("sonnet", "r", kit, 2)
for kit in K.SCRIPTS[:6]: lose("sonnet", "v", kit, 1)
v = sums(); ok("18 of 24 company rules are enough", v["repaired"]["company, in the next repo"] == [18, 24] and v["holds"], v)
lose("sonnet", "v", K.SCRIPTS[6], 1); v = sums(); ok("17 are not", not v["holds"], v)
for kit in K.SCRIPTS: put("sonnet", "v", kit, K.EVERY)
for i, kit in enumerate(K.SCRIPTS[:3]):
    put("sonnet", "v", kit, [*K.EVERY, "h1"])
    if i == 1: v = sums(); ok("two rules carried too far, none by the released one, still hold", v["holds"], v)
v = sums(); ok("three do not, while the released one carries none", not v["holds"] and v["repaired"]["carried too far"] == 3, v)
put("sonnet", "r", K.SCRIPTS[7], [*K.EVERY[2:], "h1"]); v = sums(); ok("three do, when the released one carries one", v["holds"], v)
put("sonnet", "v", K.SCRIPTS[3], [*K.EVERY, "h1"]); ok("four never do", not sums()["holds"]); reset()
for kit in K.SCRIPTS: lose("sonnet", "r", kit, 2)
for kit in K.SCRIPTS[:6]: lose("sonnet", "l", kit, 1)
v = sums(); ok("against the line: six points more, six scripts one way, are more", v["346"] == "more" and v["points more"] == 6 and v["p against the line"] == .0312, v)
put("sonnet", "l", K.SCRIPTS[5], K.EVERY); v = sums(); ok("five more in five scripts are undecided", v["346"] == "undecided", v)
for kit in K.SCRIPTS[3:5]: put("sonnet", "l", kit, K.EVERY)
ok("three more are as well", sums()["346"] == "as well")
for kit in K.SCRIPTS[:7]: put("sonnet", "l", kit, K.EVERY); lose("sonnet", "v", kit, 1)
v = sums(); ok("a plugin that is clearly behind is told the same day, and the line does better", v["tell the owner today"] and v["346"] == "the line does better", v); reset()
for kit in K.SCRIPTS: lose("sonnet", "r", kit, 2)
v = sums(2); ok("on Haiku as many as the released one are enough", v["348"] == "passed", v)
lose("haiku", "v", K.SCRIPTS[0], 1); ok("one fewer is not", sums(2)["348"] == "not passed"); put("haiku", "v", K.SCRIPTS[0], K.EVERY)
for kit in K.SCRIPTS[:5]: put("haiku", "r", kit, [*K.EVERY, "h2"])
v = sums(2); ok("a released plugin that carries five rules too far gets a row of its own", v.get("a row of its own: the released plugin carries rules too far, on") == ["haiku"], v)
reset(); judge.READERS["marked by one"] = [f"{K.SCRIPTS[0]} c1"]; lose("sonnet", "r", K.SCRIPTS[0], 1); v = sums(); key = "without the rules marked by one reader"
ok("a rule marked by one reader counts, and the points stand there without it too", v["released"]["right place"] == [55, 56] and v["released"][key] == [55, 55] and v["repaired"][key] == [55, 55], v)
judge.READERS["in dispute"] = [f"{K.SCRIPTS[0]} c2"]
try: sums(); ok("with a rule in dispute nothing is counted", False)
except SystemExit as e: ok("with a rule in dispute nothing is counted", "dispute" in str(e))
r = run("again", F, next(iter(M))); ok("a broken world starts over and is kept", r.returncode == 0 and "starts again" in r.stdout, r.stderr)
shutil.rmtree(T); print("ALL OK" if not bad else "FAILED: " + ", ".join(bad)); sys.exit(bool(bad))
