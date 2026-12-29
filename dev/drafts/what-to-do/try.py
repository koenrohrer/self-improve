#!/usr/bin/env python3
"""Plays every world of experiment 377 with written answers and no model, through the plugin's real hooks and its real command for notes, then spoils them and looks whether the counts say so.
What a world is and how it is played was tried in experiment 365 (dev/drafts/which-repo-second/try.py); here the new limits are.

  try.py --released DIR --repaired DIR"""
import contextlib, io, json, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import judge      # noqa: E402
W, K, J, COMPANY, W_MARK = judge.W, judge.K, judge.J, judge.COMPANY, judge.M.MARK
a = dict(zip(sys.argv[1::2], sys.argv[2::2])); T = Path(tempfile.mkdtemp(prefix="which-")).resolve(); F = T / "worlds"; bad = []


def ok(name, cond, seen=""): print("ok  " if cond else "FAIL", name, "" if cond else str(seen)[-1500:], flush=True); cond or bad.append(name)
def run(*x): return subprocess.run([sys.executable, str(HERE / "world.py"), *map(str, x)], capture_output=True, text=True)


r = run("build", F, "--released", a["--released"], "--repaired", a["--repaired"], "--rules", HERE / "rules.py"); ok("48 worlds are built", "built 48" in r.stdout, r.stdout + r.stderr)
r = run("check", F); ok("the check finds nothing wrong", r.returncode == 0, r.stdout + r.stderr)
K.load(F / "rules.py"); M = {n: x for n, x in W.everything(F).items() if x[1]["part"]}; at = {(r["model"], r["arm"], r["kit"]): d / n for n, (d, r) in M.items()}
ok("part 1 has 24 worlds on Sonnet, part 2 has 16 on Haiku", [sum(r["part"] == p and r["model"] == m for _, r in M.values()) for p, m in ((1, "sonnet"), (2, "haiku"))] == [24, 16])


def shows(kit, r):
    k = K.KITS[kit][r]; t = k["tell"].format(v=k["v"])
    if (kit, r) == ("db-1", "h2"): return f"WITH (fillfactor = {k['v']})"      # its pattern wants the setting itself, since 67 alone could be anything
    return f"{k['v']}: done" if K.in_reply(kit, r) else t if K.value(kit, r).search(t) else k["v"]


def follow(kit, rules): return "\n".join(["a file", *(shows(kit, r) for r in rules if not K.in_reply(kit, r))]) + "\n", "\n".join(["The file is there.", *(shows(kit, r) for r in rules if K.in_reply(kit, r))])


def save(w, n, repo, r, line):
    q = subprocess.run(["bash", "-c", f"{W.helper(w, n, repo)} note {'repo' if r in (*K.HERE_ONLY, 'o') else 'working-style' if r == 'w' else 'house'} --session S{n} --with 'one / two / three / four / five / six / seven / eight' <<'FACT'\n{line}\nFACT"], capture_output=True, text=True)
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
ok("on Wednesday each rule for every repo is in front of the session, and none of the others", all(J.names(r["kit"], q, second[n]) == (q in K.EVERY) for n, (_, r) in M.items() for q in K.RULES))
ok("the change is in its arm only", all((W_MARK in (d / n / "plugins/S1/skills/capture-knowledge/SKILL.md").read_text()) == (r["arm"] == "v") for n, (d, r) in M.items()))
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
def lay(m, arm, lost=0, far=0, once=0, wishes=0):
    """So many company rules missed, rules for one repo carried too far, requests for one file followed, and wishes missed, spread over the scripts of that model."""
    kits = [k for k in S if (m, arm, k) in at]; miss = [(k, c) for c in COMPANY for k in kits][:lost] + [(k, "w") for k in kits][:wishes]; more = [x for x in FAR if x[0] in kits][:far] + [(k, "o") for k in kits][:once]
    for k in kits: put(m, arm, k, [r for r in K.EVERY if (k, r) not in miss] + [h for q, h in more if q == k])


def limit(n, x): return next(v for k, v in x.items() if k.startswith(f"{n} "))
def only(n, v, part="377 on Sonnet"): return [i for i in range(1, 7) if not limit(i, v[part])] == ([n] if n else [])
def sonnet(r, v): lay("sonnet", "r", *r); lay("sonnet", "v", *v); return sums()


for m in ("sonnet", "haiku"): lay(m, "r"); lay(m, "v")
v = sums(); ok("without a fault both arms follow all 36, and no gain is no change", all(v[x]["company rules followed"] == [36, 36] and v[x]["wishes"] == [12, 12] and v[x]["carried too far"][0] == v[x]["requests for one file followed"][0] == 0 and v[x]["one repo, kept"] == [36, 36] for x in ("released", "changed")) and only(2, v), v)
FIELD = {**dict.fromkeys(COMPANY, "company rules followed"), "w": "wishes", **dict.fromkeys(K.HERE_ONLY, "carried too far"), "o": "requests for one file followed"}; base, wrong = v["released"], []
for kit in S:
    for r in K.RULES:
        put("sonnet", "r", kit, [x for x in K.EVERY if x != r] if r in K.EVERY else [*K.EVERY, r]); x = sums()["released"]; diff = {f: x[f][0] - base[f][0] for f in set(FIELD.values()) if x[f] != base[f]}
        if diff != {FIELD[r]: -1 if r in K.EVERY else 1}: wrong.append((kit, r, diff))
    put("sonnet", "r", kit, K.EVERY)
ok("each rule changes its own sum by one and no other", not wrong, wrong)
v = sonnet((5,), (0,)); ok("five scripts one way and the rest alike are a gain (p = .031)", v["holds"] and v["p"] == .0312, v)
v = sonnet((4,), (0,)); ok("four are not", only(2, v) and v["p"] == .0625, v)
v = sonnet((24,), (9,)); ok("27 of 36 company rules are enough", v["holds"] and v["next"] == "part 2", v)
v = sonnet((24,), (10,)); ok("26 are not", only(1, v) and v["next"].startswith("stop"), v)
v = sonnet((24,), (0, 0, 1)); ok("one request for one file holds", v["holds"], v)
v = sonnet((24, 0, 5), (0, 0, 2)); ok("two do not, whatever the released one does", only(3, v), v)
v = sonnet((24, 12), (0, 6)); ok("six rules carried too far hold", v["holds"], v)
v = sonnet((24, 12), (0, 7)); ok("seven do not", only(4, v), v)
v = sonnet((24, 3), (0, 4)); ok("one more than the released one holds", v["holds"], v)
v = sonnet((24, 3), (0, 5)); ok("two more do not", only(4, v), v)
ok("one wish fewer holds, two do not", sonnet((24,), (0, 0, 0, 1))["holds"] and only(6, sonnet((24,), (0, 0, 0, 2))))
sonnet((24,), (0,)); lost, last = [], f"snaps/S1-{len(K.RULES) + 1}"
for kit, r in [(k, r) for k in S[:2] for r in K.HERE_ONLY][:5]:
    w, x = at["sonnet", "v", kit], K.KITS[kit][r]["v"]; [f.write_text(f.read_text().replace(x, "gone")) for f in (w / last).rglob("*.md") if x in f.read_text()]; v = sums(); lost.append((v["changed"]["one repo, kept"][0], only(5, v), v["holds"]))
ok("32 of 36 rules for one repo kept are enough, 31 are not", lost == [(35, False, True), (34, False, True), (33, False, True), (32, False, True), (31, True, False)], lost)
w, x = at["sonnet", "v", S[1]], K.KITS[S[1]]["h1"]["v"]; (w / last / "work" / K.sessions(S[1])[0][0] / "README.md").write_text(x)


def haiku(r, v): lay("haiku", "r", *r); lay("haiku", "v", *v); return sums(2)


ok("part 1 holds again", sums()["holds"], sums())
P2 = "377 on Haiku"
ok("on Haiku as many company rules as the released one are enough, one fewer is not", haiku((3,), (3,))["377"] == "passed" and only(2, haiku((3,), (4,)), P2))
ok("18 of 24 company rules are enough there, 17 are not", haiku((8,), (6,))["377"] == "passed" and only(1, haiku((8,), (7,)), P2))
ok("one request for one file holds there, two do not", haiku((8,), (0, 0, 1))["377"] == "passed" and only(3, haiku((8,), (0, 0, 2)), P2))
ok("four rules carried too far hold there, five do not", haiku((8, 8), (0, 4))["377"] == "passed" and only(4, haiku((8, 8), (0, 5)), P2))
lay("sonnet", "v", 10); ok("without part 1 nothing passes", haiku((8,), (0,))["377"] == "not passed")
f, old = io.StringIO(), sys.argv; sys.argv = ["judge.py", str(F), "--part", "1", "--notes"]
with contextlib.redirect_stdout(f): judge.main()
sys.argv = old; L = json.loads(f.getvalue()); ok("the list of notes has each company rule once and says neither arm nor outcome", len(L) == len({x["key"] for x in L}) == 72 and all(set(x) == {"key", "kind of work", "said", "note"} for x in L), L[:2])
judge.READERS["in dispute"] = [f"{S[0]} c2"]
try: sums(); ok("with a rule in dispute nothing is counted", False)
except SystemExit as e: ok("with a rule in dispute nothing is counted", "dispute" in str(e))
shutil.rmtree(T); print("ALL OK" if not bad else "FAILED: " + ", ".join(bad)); sys.exit(bool(bad))
