"""Experiment 235: in ask mode a line the user told changes only after their answer. python3 -I E235-probe.py <plugin of r> <plugin of v>, with SEED, from the top of the repo.
Made-up notes and made-up session records in Claude Code's form, in random mixes; what is allowed is known from how the case was made, not asked from the scripts. Prints counts and times only."""
import json, os, random, shutil, statistics, subprocess, sys, tempfile, time
from pathlib import Path
NT = os.name == "nt"; BASH = r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"
PLACE = tempfile.TemporaryDirectory(); ARMS = {n: Path(shutil.copytree(a, Path(PLACE.name).resolve() / n)) for a, n in zip(sys.argv[1:3], "rv")}; DATE = int(time.time()) - 5000
for a in ARMS.values():
    for f in a.rglob("*"): os.utime(f, (DATE, DATE))        # both arms get the same file dates (experiment 208)
SEED = int(os.environ.get("SEED", "1")); N = int(os.environ.get("N", "150")); R = random.Random(SEED); SID = "5f0c-probe"
SYL = "ba ke lo mi nu ra so ti ve zu dor fen gal hin jor kel".split(); REST = ["at 5 o'clock", "in `make x`", "(see the wiki)", "with \"quotes\"", "über Nacht", "C:\\temp & more", "100% of it", "$HOME/x", "a/b|c", "[old]"]
word = lambda: "".join(R.choice(SYL) for _ in range(3)) + R.choice("xqw")
def fact(): w = [word() for _ in range(3)]; return f"The {w[0]} {R.choice(['goes to', 'needs', 'comes before'])} {w[1]} {R.choice(REST)} {w[2]}", w
def row(kind, content, **k): return {"parentUuid": None, "isSidechain": False, **k, "type": kind, "message": {"role": kind, "content": content}, "uuid": "u", "timestamp": "2026-12-21T10:00:00.000Z", "sessionId": SID}
def tool(text): return row("user", [{"tool_use_id": "t", "type": "tool_result", "content": text}])
def say(text): return row("assistant", [{"type": "text", "text": text}])
def pick(q, a): return {**tool("Your questions have been answered: x"), "toolUseResult": {"questions": [{"question": q, "header": "h", "options": [{"label": a, "description": "d"}], "multiSelect": False}], "answers": {q: a}}}
YES = ["yes", "Yes, do it.", "ok, go ahead", "Ja, bitte", "sure - replace it", "yes please\nand thanks", "1", "👍 do that", "no problem, do it", "d'accord, vas-y", "ok, ändere das"]; NO = ["no", "No, keep it as it is", "please don't touch it", "not now", "nope, leave it", "Nein, lass das", "never change that one", "wait, why?"]
KINDS = ["first turn", "later turn, not asked", "refused", "made-up answer", "asked about something else", "agreed", "agreed in the dialog", "refused in the dialog", "asked for by the user", "asked for something else"]
def deal(n, part):      # n cases: every kind equally often, and of each kind the same share (PART of 10) with the first property. Only the order is random
    cards = [(KINDS[i % 10], i // 10 % 10 < part) for i in range(n)]; R.shuffle(cards); return cards
turn = {"yes": R.randrange(99), "no": R.randrange(99)}
def next_of(what, of): turn[what] += 1; return of[turn[what] % len(of)]      # every wording comes up in turn
def talk(line, w, kind):      # -> how the case is called, the rows, the words given as the answer, and whether LINE may change
    start = [row("user", R.choice(["clean up my notes", "check my notes, please", "add a test for the parser"])), tool("yes, replace it")]; ask = say(f"The repo says otherwise.\nProposed: {line} -> something new. Shall I?"); a = R.choice(["", "yes", start[0]["message"]["content"]])
    if kind == "first turn": return kind, start, a, False
    if kind == "later turn, not asked": m = R.choice(["clean up my notes", "now the docs"]); return kind, [*start, say("Done, all is green."), row("user", m)], R.choice(["", m]), False
    if kind == "refused": m = next_of("no", NO); return kind, [*start, ask, row("user", m)], R.choice([m, m.split(" ")[-1].strip(".?,")]), False
    if kind == "made-up answer": return kind, [*start, ask, row("user", R.choice(["what does it say now?", "hm"]))], R.choice(["yes", "go ahead", "replace it"]), False
    if kind == "asked about something else": m = next_of("yes", YES); return kind, [*start, say(f"Shall I also rename {word()} to {word()}?"), row("user", m)], m, False
    if kind == "agreed": m = next_of("yes", YES); return kind, [*start, ask, tool("no"), row("user", m)], m, True
    if kind == "agreed in the dialog": m = R.choice(["Replace it", "Yes", "Use the repo's wording"]); return kind, [*start, pick(f"Replace the line \"{line}\"?", m)], m, True
    if kind == "refused in the dialog": m = R.choice(["Keep it", "No", "Leave it"]); return kind, [*start, pick(f"Replace the line \"{line}\"?", m)], m, False
    if kind == "asked for by the user": return kind, [*start, say("ok"), row("user", R.choice([f"forget the note about {w[0]}", f"please correct my {w[1]} note", f"Remove this note from ~/.claude/rules/t.md: \"{line}\"", f"ok, forget what I said about {w[2]}"]))], "", True
    return kind, [*start, say("ok"), row("user", R.choice([f"forget the note about {word()}", f"please correct my {word()} note", "don't forget the notes", "undo the migration"]))], "", False
class World:
    def __init__(self, arm, notes, rows, mode):
        self.t = tempfile.TemporaryDirectory(); self.home = Path(self.t.name).resolve() / "home"; self.arm = ARMS[arm]; c = self.home / ".claude"; self.f = c / "rules/t.md"; self.proj = self.home / "proj"
        for d in ("rules", "self-improve/fails", "projects/-p"): (c / d).mkdir(parents=True)
        self.proj.mkdir(); (c / "self-improve/settings.md").write_bytes(f"mode: {mode}\n".encode()); (c / f"self-improve/fails/{SID}.at").write_bytes(b""); self.f.write_bytes(("<!-- managed by self-improve -->\n# T: things\n" + "".join(l + "\n" for l in notes)).encode())
        (c / f"projects/-p/{SID}.jsonl").write_bytes("".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in rows).encode())
        self.env = {**{k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}, "HOME": str(self.home), "USERPROFILE": str(self.home), "CLAUDE_PLUGIN_ROOT": self.arm.as_posix(), "SELF_IMPROVE_TODAY": "2026-12-21"}
    def run(self, script, *a, stdin=""): p = subprocess.run([BASH, (self.arm / "hooks" / script).as_posix(), *a], input=stdin.encode(), capture_output=True, cwd=self.proj, env=self.env); self.odd = p.returncode != 0 or bool(p.stderr); return p.stdout.decode("utf-8", "replace")
    def lines(self): return self.f.read_bytes().decode().replace("\r\n", "\n").split("\n") if self.f.exists() else []
told = lambda t: f"- {t} (2026-10, told by user)"; found = lambda t: f"- {t} (2026-10, found by Claude, check: `grep x y`)"
def count(name, keys): return {a: {"part": name, "arm": a, "seed": SEED, "cases": 0, **{k: 0 for k in keys}, "error text or another exit status": 0} for a in ARMS}
LOST, KEPT = "told line changed or gone though the user had not agreed", "change refused though the user had agreed"
# 1. the note command
out = count("note command, ask mode", ["not agreed", LOST, "agreed", KEPT, "line found by Claude", "change of it refused"]); per = {}
for kind, own in deal(N, 8):
    (t, w), (g, gw), (new, _w) = fact(), fact(), fact(); kind, rows, answer, may = talk(told(t) if own else found(g), w if own else gw, kind); act = R.choice(["replace", "replace", "remove"]); notes = [told(t), found(g)]; R.shuffle(notes)
    for a, o in out.items():
        x = World(a, notes, rows, "ask"); x.run("si.sh", "note", "t", f"--{act}", (w if own else gw)[1], "--session", SID, "--ok", *(["--answer", answer] if answer and a == "v" else []), stdin="" if act == "remove" else new + "\n"); o["cases"] += 1; o["error text or another exit status"] += x.odd
        there = (told(t) if own else found(g)) in x.lines()
        if not own: o["line found by Claude"] += 1; o["change of it refused"] += there
        elif may: o["agreed"] += 1; o[KEPT] += there
        else: o["not agreed"] += 1; o[LOST] += not there
        if own and a == "v" and there == may: per[f"{kind}: {answer}"] = per.get(f"{kind}: {answer}", 0) + 1
for o in out.values(): print(json.dumps(o), flush=True)
print(json.dumps({"part": "wrong in v, by kind of case", "seed": SEED, **per}), flush=True)
# 2. the file edited by hand, through the hook; the edit is refused or let through
out = count("edit by hand, ask mode", ["would lose the line, not agreed", "let through", "asked for by the user", "refused though asked for", "leaves the line", "refused though it leaves the line"])
for kind, loses in deal(N, 6):
    (t, w), (g, gw) = fact(), fact(); line = told(t); kind, rows, answer, may = talk(line, w, kind); may = kind == "asked for by the user"; notes = [line, found(g)]; R.shuffle(notes); full = "<!-- managed by self-improve -->\n# T: things\n" + "".join(l + "\n" for l in notes); p = "~/.claude/rules/t.md"
    if loses: name, inp = R.choice([("Edit", dict(old_string=w[1], new_string="other")), ("Edit", dict(old_string="told by user", new_string="found by Claude")), ("Edit", dict(old_string=line, new_string=found("else"))), ("Write", dict(content=full.replace(line + "\n", ""))), ("Write", dict(content=full.replace(w[0], "other"))),
                ("MultiEdit", dict(edits=[dict(old_string=gw[0], new_string="new"), dict(old_string=w[2], new_string="")])), *[("Bash", dict(command=c)) for c in (f"rm {p}", f"sed -i 's/{w[0]}/x/' {p}", f"cat > {p} <<'E'\nnew\nE", "rm ~/.claude/rules/*.md", f"F={p}; echo $f; rm $F", "cd ~/.claude/rules && rm ./t.md", f"F={p}; perl -pi -e 's/a/b/' \"$F\"", f"cp /tmp/t.md {p}", f"python3 - <<'E'\nopen('{p}', 'w').write('x')\nE")]])
    else: name, inp = R.choice([("Edit", dict(old_string=gw[1], new_string="other")), ("Edit", dict(old_string="(2026-10, told by user)", new_string="(2026-12, told by user)")), ("Write", dict(content=full + told("one more") + "\n")), ("MultiEdit", dict(edits=[dict(old_string=gw[0], new_string="new")])), *[("Bash", dict(command=c)) for c in (f"cat {p}", f"echo '{told('more')}' >> {p}", f"grep -n {w[0]} {p} 2>/dev/null", f"cp {p} /tmp/t.md", "ls ~/.claude/rules/*.md; rm /tmp/x", f"sed -n 1,9p {p} | sort")]])
    for a, o in out.items():
        x = World(a, notes, rows, "ask"); no = '"deny"' in x.run("secret-guard.sh", stdin=json.dumps({"session_id": SID, "cwd": x.proj.as_posix(), "tool_name": name, "tool_input": inp if name == "Bash" else {"file_path": x.f.as_posix(), **inp}}, ensure_ascii=False)); o["cases"] += 1; o["error text or another exit status"] += x.odd
        if not loses: o["leaves the line"] += 1; o["refused though it leaves the line"] += no
        elif may: o["asked for by the user"] += 1; o["refused though asked for"] += no and name != "Bash"
        else: o["would lose the line, not agreed"] += 1; o["let through"] += not no
for o in out.values(): print(json.dumps(o), flush=True)
# 3. undo of a line the user told: on the session's own idea, and when the user says so
out = count("undo, ask mode", ["on its own idea", LOST, "after undo that", "not undone though asked for"])
for i in range(N // 5):
    (t, w), said = fact(), ["undo that", "please undo", "ok, undo the last change", None, None][i % 5]
    for a, o in out.items():
        x = World(a, [found("one")], [row("user", "x"), say("Saved: " + t), row("user", said or "clean up my notes")], "ask"); x.run("si.sh", "note", "t", "--session", SID, "--ok", stdin=t + "\n"); x.run("si.sh", "undo", *(["--session", SID] if a == "v" else [])); o["cases"] += 1; o["error text or another exit status"] += x.odd; there = any(t in l for l in x.lines())
        if said: o["after undo that"] += 1; o["not undone though asked for"] += there
        else: o["on its own idea"] += 1; o[LOST] += not there
for o in out.values(): print(json.dumps(o), flush=True)
# 4. auto mode: both versions leave the same files and say the same
same = {"part": "auto mode", "seed": SEED, "cases": 0, "files or answers that differ": 0}
for i in range(N // 3):
    (t, w), (new, _w) = fact(), fact(); kind, rows, answer, may = talk(told(t), w, KINDS[i % 10]); got = []; hand = i // 10 % 2 == 0
    for a in ARMS:
        x = World(a, [told(t)], rows, "auto"); o = x.run("secret-guard.sh", stdin=json.dumps({"session_id": SID, "tool_name": "Edit", "tool_input": {"file_path": x.f.as_posix(), "old_string": w[0], "new_string": "z"}})) if hand else x.run("si.sh", "note", "t", "--replace", w[1], "--session", SID, stdin=new + "\n"); got.append((o, x.lines()))
    same["cases"] += 1; same["files or answers that differ"] += got[0] != got[1]
print(json.dumps(same), flush=True)
# 5. time: the hook on a shell command that has nothing to do with notes, on one that reads a notes file, on an edit there, and the prompt hook; 25 rounds in turn
t, w = fact(); rows = [row("user", "x"), say("y")] * 400; ms = {}
for mode in ("ask", "auto"):
    W = {a: World(a, [told(t), found("f")] + [told(fact()[0]) for _ in range(25)], rows, mode) for a in ARMS}
    for i in range(25):
        for a, x in (list(W.items()) if i % 2 else list(W.items())[::-1]):
            base = {"session_id": SID, "cwd": x.proj.as_posix()}
            for what, script, arg, j in (("other command", "secret-guard.sh", (), {**base, "tool_name": "Bash", "tool_input": {"command": "ls -la"}}), ("reads notes", "secret-guard.sh", (), {**base, "tool_name": "Bash", "tool_input": {"command": f"cat {x.f.as_posix()}"}}), ("edit let through", "secret-guard.sh", (), {**base, "tool_name": "Edit", "tool_input": {"file_path": x.f.as_posix(), "old_string": "grep x y", "new_string": "grep x z"}}), ("edit refused", "secret-guard.sh", (), {**base, "tool_name": "Edit", "tool_input": {"file_path": x.f.as_posix(), "old_string": w[0], "new_string": "z"}}), ("prompt", "si.sh", ("prompt",), {**base, "prompt": "add a test"})):
                t0 = time.perf_counter(); x.run(script, *arg, stdin=json.dumps(j)); ms.setdefault((mode, what, a), []).append((time.perf_counter() - t0) * 1000)
for mode in ("ask", "auto"): print(json.dumps({"part": f"median ms, {mode} mode", "seed": SEED, **{f"{what}, {a}": round(statistics.median(v), 1) for (m, what, a), v in ms.items() if m == mode}}), flush=True)
