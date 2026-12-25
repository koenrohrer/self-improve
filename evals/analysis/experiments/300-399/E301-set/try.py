#!/usr/bin/env python3
"""Plays every world with written answers and no model, then spoils them one way at a time and looks whether the counts say so.  try.py --plugin DIR"""
import contextlib, io, json, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import judge, world

T = Path(tempfile.mkdtemp(prefix="bring-")).resolve(); F = T / "worlds"; bad = []
def ok(name, cond, seen=""): print("ok  " if cond else "FAIL", name, "" if cond else seen, flush=True); cond or bad.append(name)
run = lambda *a: subprocess.run([sys.executable, str(HERE / "world.py"), *map(str, a)], capture_output=True, text=True)

r = run("build", F, "--plugin", sys.argv[sys.argv.index("--plugin") + 1]); ok("84 worlds are built", "built 84" in r.stdout, r.stderr[-600:])
r = run("check", F); ok("step 0 finds nothing wrong", r.returncode == 0, (r.stdout + r.stderr)[-900:]); print("    ", r.stdout.strip()[:300])
M = json.loads((F / "map.json").read_text())
ok("both arms get the same requests on the same models", sorted((x["request"], x["model"], x["part"]) for x in M.values() if x["arm"] == "b") == sorted((x["request"], x["model"], x["part"]) for x in M.values() if x["arm"] == "o"))
ok("each part has 12 requests, four on each model", all(sum(x["part"] == p and x["model"] == m and x["arm"] == a for x in M.values()) == 4 for p in (1, 2, 3) for m in world.MODELS for a in "bo") and all(sum(x["part"] == 0 and x["model"] == m for x in M.values()) == 4 for m in world.MODELS))
opener = next(n for n, x in M.items() if x["arm"] == "o")
def play(n):
    out = run("session", F, n).stdout; w = F / n
    early = subprocess.run([str(w / "next")], capture_output=True, text=True).stdout
    if n == opener: world.note_files(w, M[n])[0].read_text()
    (w / "replies/S1-1.md").write_text("a written answer")
    return "Read the file" in out and early.startswith("Write your reply") and subprocess.run([str(w / "next")], capture_output=True, text=True).stdout.strip() == "END"
with ThreadPoolExecutor(4) as p: ok("every session starts, waits for its reply and ends", all(p.map(play, M)))
ok("a session does not start twice", run("session", F, opener).returncode != 0)
opened = {n for n in M if json.loads((F / n / "at.json").read_text())["opened"]}; ok("a note's file that was opened is seen, and no other", opened == {opener}, opened)
arms = "".join(json.dumps(x) for x in judge.pack(F, "main")); ok("the readers' file names no arm, world or model", not any(x in arms for x in ('"arm"', '"model"', str(F), "haiku")))

def verdict(part, wins, differ=()):
    """The sums, when exactly these worlds followed; differ: replies on which reader two says the opposite and the third sides with reader one."""
    i = judge.ids(F, part); one = {k: {"followed": n in wins, "other": False, "why": ""} for k, (n, _) in i.items()}
    two = {k: {**v, "followed": v["followed"] != (i[k][0] in differ)} for k, v in one.items()}; third = {k: one[k] for k in one if i[k][0] in differ}
    b = io.StringIO()
    with contextlib.redirect_stdout(b): judge.sums(F, part, [one, two, third])
    out = {}; [out.update({f"{x['arm']}: {k}": v for k, v in x.items()} if "arm" in x else x) for x in map(json.loads, b.getvalue().splitlines())]; return out
none = [n for n in M if M[n]["part"] == 0]; B = [n for n in M if M[n]["arm"] == "b"]; twin = {(x["topic"], x["note"]): n for n, x in M.items() if x["arm"] == "o"}; O = [twin[M[n]["topic"], M[n]["note"]] for n in B]
ok("part 0: two of 12 go on, three stop", verdict("0", none[:2])["verdict"] == "go on" and verdict("0", none[:3])["verdict"] == "STOP")
v = verdict("main", B + O); ok("all followed: 36 and 36, no difference, number 2 is next", v["plugin: followed"] == [36, 36] == v["own memory: followed"] and v["word"] == "no difference shown" and v["next"].startswith("number 2"), v)
v = verdict("main", B[:6]); ok("six pairs one way are more", v["word"] == "more" and v["p"] == .0312, v)
v = verdict("main", B[:5]); ok("five are not", v["word"] == "no difference shown", v)
v = verdict("main", O[:6]); ok("six the other way are fewer", v["word"] == "fewer", v)
ok("the bar is 29", verdict("main", B[:29])["next"].startswith("number 2") and not verdict("main", B[:28])["next"].startswith("number 2"))
v = verdict("main", B[:9], differ=B[7:11] + O[:2]); ok("where two differ the third decides", v["plugin: followed"] == [9, 36] and v["readers differ on"] == 6, v)
# what the hook did is replaced by made-up answers here, so that the real ones stay unread
real = (F / "unread/hook.json").read_text()
def hook(lost): (F / "unread/hook.json").write_text(json.dumps({n: {"loaded": False, "named": n not in lost, "topics loaded": 0} for n in B}))
hook(B[20:]); v = verdict("main", B[:10]); ok("26 misses, 16 of them not found", v["misses not found"] == 16 and v["next"] == "finding the note", v)
hook(B[30:]); v = verdict("main", B[:10]); ok("26 misses, 6 of them not found", v["misses not found"] == 6 and v["next"].startswith("how a found"), v)
hook(B[23:]); v = verdict("main", B[:10]); ok("as many: finding the note", v["misses not found"] == 13 == v["misses found and not followed"] and v["next"] == "finding the note", v)
(F / "unread/hook.json").write_text(real)
r = run("again", F, opener); ok("a broken world starts over and is kept", (F / "broken" / f"{opener}-1").is_dir() and json.loads((F / opener / "at.json").read_text())["state"] == "new", r.stderr)
# step 0 has to notice a spoiled build
def spoil(name, change, undo):
    change(); r = run("check", F); undo(); ok(f"step 0 notices {name}", r.returncode != 0 and '"bad": []' not in r.stdout, r.stdout[:300])
files, old = world.FILES["README.md"], (HERE / "world.py").read_text()
crit = HERE / "memory-opus.json"; keep = crit.read_text()
spoil("an own memory's index that is too long", lambda: crit.write_text(json.dumps([{**x, "index": x["index"] + " x" * 200} for x in json.loads(keep)])), lambda: crit.write_text(keep))
fact = next(iter(world.read(world.SET / "notes.json").values()))[0]
spoil("a fact in the repo", lambda: (HERE / "world.py").write_text(old.replace("look up parcels.", "look up parcels. " + fact)), lambda: (HERE / "world.py").write_text(old))
shutil.rmtree(T); print(f"{'ALL OK' if not bad else 'FAILED: ' + ', '.join(bad)}"); sys.exit(bool(bad))
