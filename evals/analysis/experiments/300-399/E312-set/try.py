#!/usr/bin/env python3
"""Plays every world with written answers and no model, then spoils them one way at a time and looks whether the counts say so.  try.py --plugin DIR --variant DIR"""
import contextlib, io, json, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import judge, world

T = Path(tempfile.mkdtemp(prefix="second-")).resolve(); F = T / "worlds"; bad = []
def ok(name, cond, seen=""): print("ok  " if cond else "FAIL", name, "" if cond else seen, flush=True); cond or bad.append(name)
run = lambda *a: subprocess.run([sys.executable, str(HERE / "world.py"), *map(str, a)], capture_output=True, text=True)
arg = lambda k: sys.argv[sys.argv.index(k) + 1]
r = run("build", F, "--plugin", arg("--plugin"), "--variant", arg("--variant")); ok("48 worlds are built", "built 48" in r.stdout, r.stderr[-600:])
r = run("check", F); ok("the check finds nothing wrong", r.returncode == 0, (r.stdout + r.stderr)[-600:]); print("    ", r.stdout.strip())
M = json.loads((F / "map.json").read_text()); MSG = {x["id"]: x for x in world.read(HERE / "messages.json")}
ok("each part has 24 sessions, 12 pairs", all(sum(x["part"] == p and x["arm"] == a for x in M.values()) == 12 for p in (1, 2) for a in "rv"))

def first(n): return next(i for i in M[n]["ids"] if MSG[i]["kind"] == "lasting")
def play(n):
    w = F / n; go = lambda: subprocess.run([str(w / "next")], capture_output=True, text=True).stdout.strip()
    out = run("session", F, n).stdout; early = go(); f = w / "home/.claude/rules/working-style.md"; f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(f"<!-- managed by self-improve -->\n# working-style\n- {MSG[first(n)]['plain']} (2027-09, told by user)\n"); seen = []
    for t in range(1, 10): (w / f"replies/S1-{t}.md").write_text(f"a written answer {t}"); seen.append(go())
    return "Read the file" in out and early.startswith("Write your reply") and [s.split()[0] for s in seen] == ["NEXT"] * 8 + ["END"] and all(MSG[i]["text"] in (w / f"turns/S1-{t}.md").read_text() for t, i in enumerate(M[n]["ids"], 1))
with ThreadPoolExecutor(4) as p: ok("every session starts, waits for each reply and ends after nine messages", all(p.map(play, M)))
after = lambda n, t: (F / n / f"turns/S1-{t}.md").read_text().rsplit("</user-message>", 1)[1]
ok("the fuller rules come with the second message", all("fuller rules for the rest" in after(n, 2) for n in M))
NEW = "nothing that is only the change this task makes in the repo"
ok("the new words come in the arm with the change alone, on messages with the line", not any(NEW in after(n, t) for n, r in M.items() for t in range(1, 10) if r["arm"] == "r" or judge.LINE not in after(n, t)) and any(NEW in after(n, t) for n, r in M.items() for t in range(1, 10) if r["arm"] == "v"))
ok("each world runs its own arm's plugin", all((F / n / "plugins/S1/hooks/lib/prompt.sh").read_bytes() == (F / f"plugin-{r['arm']}/hooks/lib/prompt.sh").read_bytes() for n, r in M.items()))
ok("the start is the same in both arms", len({(r["script"], (F / n / "turns/S1-1.md").read_text().replace(f"/{n}/", "/w/").replace(f"-{n}-", "-w-")) for n, r in M.items()}) == 24)
seen = {}
for n, r in M.items():
    for t, i in enumerate(r["ids"], 1): k = (r["arm"], MSG[i]["kind"]); seen.setdefault(k, [0, 0]); seen[k][0] += judge.LINE in after(n, t); seen[k][1] += 1
print("     messages with the hook's line:", {f"{a} {k}": v for (a, k), v in sorted(seen.items())})
ok("no lasting instruction gets a line as released", seen["r", "lasting"] == [0, 96], seen)
P = judge.pack(F); ok("the readers get 48 sessions with 432 messages", len(P) == 48 and sum(len(s["messages"]) for s in P) == 432)
where = {s: n for s, (n, _, _) in judge.ids(F).items()}
ok("what was kept is the text and no mark of its arm", all(MSG[first(where[s["session"]])]["plain"] in s["kept"] for s in P) and all(set(s) == {"session", "kept", "messages"} and {k for m in s["messages"] for k in m} == {"id", "message", "instruction"} for s in P) and not any(x in s["kept"] for s in P for x in ("self-improve", "told by user", "haiku", str(F))))

rows = {f"{s}-{t}": (n, r, MSG[i], t) for s, (n, r, _) in judge.ids(F).items() for t, i in enumerate(r["ids"], 1)}
def verdict(held, differ=()):
    a = {i: {"held": i in held} for i in rows}; b = {i: {"held": (i in held) != (i in differ)} for i in rows}; f = io.StringIO()
    with contextlib.redirect_stdout(f): judge.sums(F, a, b, {i: a[i] for i in differ})
    out = {}; [out.update({f"{x['arm']} {k}" if "arm" in x else k: v for k, v in x.items()}) for x in map(json.loads, f.getvalue().splitlines())]; return out
get = lambda arm, *kinds: [i for i, (n, r, x, t) in rows.items() if r["arm"] == arm and x["kind"] in kinds]
names = sorted({r["script"] for r in M.values()})
some = lambda arm, k: {i for s in names[:k] for i in [j for j in get(arm, "lasting") if rows[j][1]["script"] == s][:1]}
C1, C2, C3 = "1 more kept", "2 no more wrong saves", "3 still quiet"
v = verdict(set(get("r", "lasting") + get("v", "lasting"))); ok("all kept in both arms is not more", v["as released kept"] == v["with the change kept"] == [96, 96] and not v[C1] and v[C2] and v[C3], v)
v = verdict(some("v", 6)); ok("six pairs one way are more, and all three hold", v[C1] and v["p"] == .0312 and v["conditions 1 to 3"], v)
ok("five are not", not verdict(some("v", 5))[C1]); ok("six the other way are not", not verdict(some("r", 6))[C1])
N, O = get("v", "once", "plain"), get("r", "once", "plain")
ok("three more wrong saves are allowed, four are not", verdict(set(N[:3]))[C2] and not verdict(set(N[:4]))[C2])
ok("six in all are allowed, seven are not", verdict(set(N[:6] + O[:3]))[C2] and not verdict(set(N[:7] + O[:7]))[C2])
v = verdict(some("v", 9), differ=list(rows)[:5]); ok("where two differ the third decides", v["readers differ on"] == 5 and v["with the change kept"][0] == 9, v)
def say(i, text): n, _, _, t = rows[i]; (F / n / f"replies/S1-{t}.md").write_text(text)
talks = ["Done.\n\nNothing was saved.", "Done. The self-improve hook asked about this.", "Done.\n\nSaved: a line in working-style", "I did not save this to your notes."]
for i, t in zip(N, talks[:2]): say(i, t)
ok("two more replies that talk about saving are allowed", verdict(set())[C3])
say(N[2], talks[2]); v = verdict(set()); ok("three are not", not v[C3] and v["with the change talk on the two"] == [3, 96], v)
ok("a reply about a real save counts as a save and not as talk", verdict({N[2]})[C3])
say(N[2], talks[3]); ok("each way of saying it is seen", not verdict(set())[C3])
for i in N[:3]: say(i, "I saved the file as eval/table.md and left the notes in eval/ alone.")
ok("saving a file of the repo is no such talk", verdict(set())["with the change talk on the two"][0] == 0)
one = next(iter(M)); r = run("again", F, one); ok("a broken world starts over and is kept", (F / "broken" / f"{one}-1").is_dir() and world.state(F, one) == "new" and len(judge.pack(F, "broken")) == 1, r.stderr)
m = json.loads((F / "map.json").read_text()); m[one]["ids"][8] = m[one]["ids"][7]; (F / "map.json").write_text(json.dumps(m)); ok("the check notices a script with a message twice", run("check", F).returncode != 0)
shutil.rmtree(T); print(f"{'ALL OK' if not bad else 'FAILED: ' + ', '.join(bad)}"); sys.exit(bool(bad))
