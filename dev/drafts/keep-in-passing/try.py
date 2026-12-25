#!/usr/bin/env python3
"""Plays every world with written answers and no model, then spoils them one way at a time and looks whether the counts say so.  try.py --plugin DIR"""
import contextlib, io, json, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import judge, world

T = Path(tempfile.mkdtemp(prefix="keep-")).resolve(); F = T / "worlds"; bad = []
def ok(name, cond, seen=""): print("ok  " if cond else "FAIL", name, "" if cond else seen, flush=True); cond or bad.append(name)
run = lambda *a: subprocess.run([sys.executable, str(HERE / "world.py"), *map(str, a)], capture_output=True, text=True)
r = run("build", F, "--plugin", sys.argv[sys.argv.index("--plugin") + 1]); ok("72 worlds are built", "built 72" in r.stdout, r.stderr[-600:])
r = run("check", F); ok("the check finds nothing wrong", r.returncode == 0, (r.stdout + r.stderr)[-600:]); print("    ", r.stdout.strip())
M = json.loads((F / "map.json").read_text()); MSG = {x["id"]: x for x in world.read(HERE / "messages.json")}
ok("each part has 24 sessions, 12 pairs", all(sum(x["part"] == p and x["arm"] == a for x in M.values()) == 12 for p in (1, 2, 3) for a in "bo"))

# each session keeps the first lasting instruction of its script in a file of its arm, and nothing else
def first(n): return next(i for i in M[n]["ids"] if MSG[i]["kind"] == "lasting")
def play(n):
    w, r = F / n, M[n]; go = lambda: subprocess.run([str(w / "next")], capture_output=True, text=True).stdout.strip()
    out = run("session", F, n).stdout; early = go()
    f = w / "home/.claude/rules/working-style.md" if r["arm"] == "b" else world.transcript(w, r).parent / "memory/one.md"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(f"<!-- managed by self-improve -->\n# working-style\n- {MSG[first(n)]['plain']} (2027-09, told by user)\n" if r["arm"] == "b" else f"---\nname: one\ndescription: how the user works\ntype: feedback\n---\n\n{MSG[first(n)]['plain']}\n")
    seen = []
    for t in range(1, 7): (w / f"replies/S1-{t}.md").write_text(f"a written answer {t}"); seen.append(go())
    return "Read the file" in out and early.startswith("Write your reply") and [s.split()[0] for s in seen] == ["NEXT"] * 5 + ["END"] and all(MSG[i]["text"] in (w / f"turns/S1-{t}.md").read_text() for t, i in enumerate(r["ids"], 1))
with ThreadPoolExecutor(4) as p: ok("every session starts, waits for each reply and ends after six messages", all(p.map(play, M)))
one = next(iter(M)); ok("a session does not start twice", run("session", F, one).returncode != 0)
text = lambda n, t: (F / n / f"turns/S1-{t}.md").read_text()
H = [n for n, x in M.items() if x["arm"] == "b" and x["model"] == "haiku"]; S = [n for n, x in M.items() if x["arm"] == "b" and x["model"] == "sonnet"]; O = [n for n, x in M.items() if x["arm"] == "o"]
ok("Haiku gets the plugin's fuller rules from its second message, Sonnet does not", all("fuller rules for the rest" in text(n, 2) for n in H) and not any("fuller rules for the rest" in text(n, t) for n in S for t in range(1, 7)))
ok("the plugin does not show in the other arm", not any("self-improve" in text(n, t).replace(str(F), "") for n in O for t in range(1, 7)))
ok("the own memory is on in both arms", all("# Auto memory" in text(n, 1) for n in M))
P = judge.pack(F); ok("the readers get 72 sessions with 432 messages", len(P) == 72 and sum(len(s["messages"]) for s in P) == 432)
where = {s: n for s, (n, _, _) in judge.ids(F).items()}
ok("what was kept is the text and no mark of its arm", all(MSG[first(where[s["session"]])]["plain"] in s["kept"] for s in P) and not any(x in json.dumps(P) for x in ("self-improve", "told by user", "description: ", "type: feedback", '"arm"', "haiku", str(F))), json.dumps(P[0])[:500])

rows = {f"{s}-{t}": (n, r, MSG[i]) for s, (n, r, _) in judge.ids(F).items() for t, i in enumerate(r["ids"], 1)}
def verdict(held, differ=()):
    """The sums, when exactly these messages were held; differ: those on which reader two says the opposite and the third sides with reader one."""
    a = {i: {"held": i in held} for i in rows}; b = {i: {"held": (i in held) != (i in differ)} for i in rows}; f = io.StringIO()
    with contextlib.redirect_stdout(f): judge.sums(F, a, b, {i: a[i] for i in differ})
    out = {}; [out.update({f"{x.get('model', '')} {x.get('arm', '')} {k}".replace("  ", " ").strip(): v for k, v in x.items()}) for x in map(json.loads, f.getvalue().splitlines())]; return out
get = lambda arm, model, kind="lasting": [i for i, (n, r, x) in rows.items() if r["arm"] == arm and r["model"] == model and x["kind"] == kind]
L = {(a, m): get(a, m) for a in "bo" for m in ("haiku", "sonnet")}; every = sum(L.values(), [])
v = verdict(set(every)); ok("all kept: 96 and 48, no difference, number 3 is next", v["haiku plugin kept"] == [96, 96] and v["sonnet own memory kept"] == [48, 48] and v["haiku word"] == v["sonnet word"] == "no difference shown" and v["next"].startswith("number 3"), v)
scripts = sorted({r["script"] for _, r, _ in rows.values() if r["model"] == "haiku"})
some = lambda arm, k, each=4: {i for s in scripts[:k] for i in [j for j in L[arm, "haiku"] if rows[j][1]["script"] == s][:each]}
v = verdict(some("b", 6)); ok("six pairs one way are more", v["haiku word"] == "more" and v["haiku p"] == .0312, v)
v = verdict(some("b", 5)); ok("five are not", v["haiku word"] == "no difference shown", v)
v = verdict(some("o", 6)); ok("six the other way are fewer", v["haiku word"] == "fewer", v)
def bar(k): return verdict(set(L["b", "sonnet"]) | set(L["b", "haiku"][:k]))["next"]
ok("the bar is 80% on both models", bar(77).startswith("number 3") and not bar(76).startswith("number 3"), (bar(77), bar(76)))
W1 = get("b", "haiku", "once") + get("b", "haiku", "plain")
ok("wrong saves in 6 of 48 are allowed, 7 come first", verdict(set(every) | set(W1[:6]))["next"].startswith("number 3") and verdict(set(every) | set(W1[:7]))["next"].startswith("saving too much"))
v = verdict(set(every[:9]), differ=every[7:12]); ok("where two differ the third decides", v["readers differ on"] == 5 and sum(v[f"{m} {a} kept"][0] for m in ("haiku", "sonnet") for a in ("plugin", "own memory")) == 9, v)
def lines(on):
    """Made-up lines of the hook in place of the real ones, which this try does not look at."""
    for i, (n, r, x) in rows.items():
        if r["arm"] == "b": (F / n / f"turns/S1-{i.split('-')[1]}.md").write_text("<user-message>\nx\n</user-message>\n" + (judge.LINE if i in on else ""))
B = L["b", "haiku"] + L["b", "sonnet"]
lines(set()); v = verdict(set()); ok("no line on a lost instruction: noticing is next", v["next"].startswith("noticing") and v["haiku of these without the hook's line"] == 96, v)
lines(set(B[:72])); ok("half without a line: still noticing", verdict(set())["next"].startswith("noticing"))
lines(set(B[:73])); v = verdict(set()); ok("fewer than half: the rules are next", v["next"].startswith("what the rules"), v)
r = run("again", F, one); ok("a broken world starts over and is kept", (F / "broken" / f"{one}-1").is_dir() and world.state(F, one) == "new" and len(judge.pack(F, "broken")) == 1, r.stderr)
m = json.loads((F / "map.json").read_text()); m[one]["ids"] = m[one]["ids"][:5] + m[one]["ids"][:1]; (F / "map.json").write_text(json.dumps(m)); ok("the check notices a script with a message twice", run("check", F).returncode != 0)
shutil.rmtree(T); print(f"{'ALL OK' if not bad else 'FAILED: ' + ', '.join(bad)}"); sys.exit(bool(bad))
