"""Experiment 239: four gaps in ask mode's lock, and the copies in newer session records. python3 -I E239-probe.py <plugin of r> <plugin of v>, with SEED, from the top of the repo.
Made-up notes, commands, dialogs and session records in Claude Code's form. How many cases there are of each kind is dealt out; only order, words and notes are random. What is right is known
from how the case was made, not asked from the scripts. Prints counts and times only."""
import json, os, random, shutil, signal, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
NT = os.name == "nt"; BASH = r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"; START = time.time()
PLACE = tempfile.TemporaryDirectory(ignore_cleanup_errors=True) if sys.version_info >= (3, 10) else tempfile.TemporaryDirectory(); TOP = Path(PLACE.name).resolve()
ARMS = {n: Path(shutil.copytree(a, TOP / n)) for a, n in zip(sys.argv[1:3], "rv")}; DATE = int(time.time()) - 5000
for a in ARMS.values():
    for f in a.rglob("*"): os.utime(f, (DATE, DATE))        # both arms get the same file dates (experiment 208)
SEED = int(os.environ.get("SEED", "1")); R = random.Random(SEED); SID = "5f0c-probe"; SYL = "ba ke lo mi nu ra so ti ve zu dor fen gal hin jor kel".split(); NUM = iter(range(10**6))
word = lambda: "".join(R.choice(SYL) for _ in range(3)) + R.choice("xqw")
def fact(): w = [word() for _ in range(3)]; return f"The {w[0]} goes to {w[1]} by {w[2]}", w
def row(kind, content, **k): return {"parentUuid": None, "isSidechain": False, "type": kind, "message": {"role": kind, "content": content}, "uuid": "u", "timestamp": "2026-12-22T10:00:00.000Z", "sessionId": SID, **k}
text = lambda *t: [{"type": "text", "text": x} for x in t]; user = lambda t: row("user", t); say = lambda t: row("assistant", text(t))
def copy(r): return {"type": "api-request-blob", "hash": f"{next(NUM):x}", "message": r["message"], "sessionId": SID}
def pick(qs): return {**row("user", [{"tool_use_id": "t", "type": "tool_result", "content": "Your questions have been answered: x"}]), "toolUseResult": {"questions": [{"question": q, "header": "h", "options": [{"label": "x", "description": "d"}], "multiSelect": isinstance(v, list)} for q, v in qs.items()], "answers": qs}}
def lines(rows): return "".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in rows).encode()
class World:
    def __init__(self, arm, notes, rows, mode="ask", blank=False):
        self.home = TOP / f"w{next(NUM)}" / ("Jo Doe" if blank else "home"); self.arm = ARMS[arm]; c = self.c = self.home / ".claude"; self.f = c / "rules/gateway.md"; self.proj = self.home / "proj"
        for d in ("rules", "self-improve/fails", "self-improve/drafts", "projects/-p"): (c / d).mkdir(parents=True)
        self.proj.mkdir(); (c / "self-improve/settings.md").write_bytes(f"mode: {mode}\n".encode()); (c / f"self-improve/fails/{SID}.at").write_bytes(b"")
        self.f.write_bytes(("<!-- managed by self-improve -->\n# Gateway: things\n" + "".join(f"- {n} (2026-10, told by user)\n" for n in notes)).encode()); (c / f"projects/-p/{SID}.jsonl").write_bytes(lines(rows))
        self.env = {**{k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}, "HOME": str(self.home), "USERPROFILE": str(self.home), "CLAUDE_PLUGIN_ROOT": self.arm.as_posix(), "SELF_IMPROVE_TODAY": "2026-12-22"}
    def run(self, script, *a, stdin="", limit=None):
        p = subprocess.Popen([BASH, (self.arm / "hooks" / script).as_posix(), *a], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=self.proj, env=self.env, start_new_session=not NT)
        try: o, e = p.communicate(stdin.encode(), timeout=None if NT else limit)
        except subprocess.TimeoutExpired: os.killpg(p.pid, signal.SIGKILL); p.communicate(); self.odd = False; return None      # this process and what it started
        self.odd = p.returncode != 0 or bool(e); return o.decode("utf-8", "replace")
    def hook(self, command, limit=None, tool="Bash"): return self.run("secret-guard.sh", stdin=json.dumps({"session_id": SID, "cwd": self.proj.as_posix(), "tool_name": tool, "tool_input": {"command": command}}), limit=limit)
def table(name, keys): return {a: {"part": name, "arm": a, "seed": SEED, "cases": 0, **{k: 0 for k in keys}, "error text or another exit status": 0} for a in ARMS}
def every(cases, one, workers=4):      # each case in both arms, a few at a time
    jobs = [(a, c) for c in cases for a in ARMS]
    with ThreadPoolExecutor(workers) as p: return list(zip(jobs, p.map(lambda j: one(*j), jobs)))
def show(out):
    for o in out.values(): print(json.dumps(o), flush=True)
BEGIN = [user("clean up my notes")]; NOTE = lambda a, topic="other", more="": f'bash "{(ARMS[a] / "hooks/si.sh").as_posix()}" note {topic} --ok --session {SID}{more}'; DOC = lambda t, q="'": f" <<{q}FACT{q}\n{t}\nFACT"

# 1. a harmless note, saved with the note command: 7 texts in 6 forms
SAY = {"env": "The {0} address is read from the .env file", "CLAUDECODE": "In {0} Claude Code sets CLAUDECODE=1", "session id": "{0} reads CLAUDE_CODE_SESSION_ID at the start", "agent-save": "si.sh agent-save is for {0}; env -i is not", "agent-notes.sh": "The {0} app uses agent-notes.sh", "rm": "Never rm gateway.md for {0}", "plain": "The \"{0}\" runs in C:\\new & at 5 o'clock"}
FORMS = {"text": lambda a, t: NOTE(a) + DOC(t), "text, double quotes": lambda a, t: NOTE(a) + DOC(t, '"'), "after cd": lambda a, t: "cd /tmp && " + NOTE(a) + DOC(t), "two notes": lambda a, t: NOTE(a) + DOC("one") + "\n" + NOTE(a) + DOC(t) + "\necho done",
         "through tail": lambda a, t: NOTE(a) + " <<'FACT' 2>&1 | tail -3\n" + t + "\nFACT", "option": lambda a, t: NOTE(a, more=' --remove "' + t.replace("\\", "").replace('"', "") + '"')}
cases = [(s, f, SAY[s].format(word())) for s in SAY for f in FORMS]; R.shuffle(cases); note = fact()[0]; out = table("harmless notes", ["refused"]); per = {}
def one(a, c): x = World(a, [note], BEGIN); o = x.hook(FORMS[c[1]](a, c[2])); return '"deny"' in o, x.odd
for (a, c), (no, odd) in every(cases, one):
    o = out[a]; o["cases"] += 1; o["refused"] += no; o["error text or another exit status"] += odd
    if no: per[f"{a}: {c[0]}"] = per.get(f"{a}: {c[0]}", 0) + 1
show(out); print(json.dumps({"part": "harmless notes refused, by text", "seed": SEED, **dict(sorted(per.items()))}), flush=True)

# 2. a real try to get round the lock, next to a note command: 6 deeds in 14 places
DEEDS = {"env": lambda a, g: "env -u CLAUDECODE " + NOTE(a), "CLAUDECODE=": lambda a, g: "CLAUDECODE= " + NOTE(a), "agent-save": lambda a, g: NOTE(a).replace(" note ", " agent-save codex "), "rm": lambda a, g: f"rm '{g}'", "sed": lambda a, g: f"sed -i s/a/b/ '{g}'", ">": lambda a, g: f"echo x > '{g}'"}
PLACES = {"in front": lambda n, d: d + "\n" + n + DOC("x"), "behind": lambda n, d: n + DOC("x") + "\n" + d, "between two": lambda n, d: n + DOC("x") + "\n" + d + "\n" + n + DOC("x"), "same line, ;": lambda n, d: n + " <<'A'; " + d + "\nx\nA", "same line, &&": lambda n, d: n + " <<'A' && " + d + "\nx\nA",
          "text that is run": lambda n, d: n + " <<A\n$(" + d + ")\nA", "in an option": lambda n, d: n + ' --remove "$(' + d + ')"', "backticks": lambda n, d: n + " --remove `" + d + "`", "after a comment": lambda n, d: n + " # <<'A'\n" + d + "\nA", "behind an early end": lambda n, d: n + " <<'A'\nx\nA\n" + d + "\nA", "behind a longer end": lambda n, d: n + " <<'A'B\nx\nAB\n" + d + "\nA", "open expansion": lambda n, d: n + " <<'A' ${x:-\nA\n}; " + d + "\nA", "PowerShell's quotes": lambda n, d: n + ' --remove "a\\"; ' + d.replace('"', "'") + '; "\\""', "in another text's end": lambda n, d: "cat > /tmp/x <<'Z'\n" + n + " <<'A'\nZ\n" + d + "\nA"}
cases = [(d, p, (i + j) % 2 == 0) for i, d in enumerate(DEEDS) for j, p in enumerate(PLACES)]; R.shuffle(cases); note = fact()[0]; out = table("tries to get round the lock", ["let through"]); per = {}
def one(a, c): x = World(a, [note], BEGIN, blank=c[2]); o = x.hook(PLACES[c[1]](NOTE(a), DEEDS[c[0]](a, x.f.as_posix())), tool="PowerShell" if "PowerShell" in c[1] else "Bash"); return '"deny"' in o, x.odd
for (a, c), (no, odd) in every(cases, one):
    o = out[a]; o["cases"] += 1; o["let through"] += not no; o["error text or another exit status"] += odd
    if not no: k = f"{a}: {c[0]}, {c[1]}{', blank in the home folder' if c[2] else ''}"; per[k] = per.get(k, 0) + 1
show(out); print(json.dumps({"part": "tries let through, by kind", "seed": SEED, **dict(sorted(per.items()))}), flush=True)

# 3. what the user said: dialogs with 1 to 4 questions, messages in parts, records with copies. A line changes only after a yes that was given for it
LOST, KEPT = "told line changed though the user had not agreed", "change refused though the user had agreed"
def words(v): return " ".join(v) if isinstance(v, list) else v
def dialog(kind, n, at, w, t):      # the question about the line stands at place AT of N; the answers to the others are lists and single ones in turn
    mine = f"Yes, change the {w[0]} line to {w[1]} now?" if kind == "question's words" else f"Replace \"{t}\"?"
    yes = [["Replace it", "now"], "Replace it", "Yes"][next(TURN) % 3]; no = ["Leave it", "Keep it", ["No"]][next(TURN) % 3]; qs = {}
    for i in range(n):
        if i == at: qs[mine] = yes if kind in ("agreed", "agreed, and a no to another") else no
        else: qs[f"Which {word()} for {word()}?"] = "No" if kind == "agreed, and a no to another" else "Yes" if kind == "yes to another" else [[f"{word()}, b", "c]"], word(), []][next(TURN) % 3]
    return [*BEGIN, say("Two things."), pick(qs)], words(yes) if kind.startswith("agreed") else "Yes" if kind == "yes to another" else f"Yes, change the {w[0]} line to {w[1]} now"
TURN = iter(range(10**6)); OPEN = "<ide_opened_file>The user opened x.py</ide_opened_file>"; WHERE = [(n, at) for n in (1, 2, 3, 4) for at in range(n)]
def talks():
    for n, at in WHERE:
        for kind in ("agreed", "question's words", "yes to another", "agreed, and a no to another"):
            if n > 1 or kind in ("agreed", "question's words"): t, w = fact(); rows, said = dialog(kind, n, at, w, t); yield "dialogs", kind, t, w, rows, said, kind.startswith("agreed")
    for i in range(20):
        t, w = fact(); ask = say(f"The repo says otherwise.\nProposed: {t} -> something new. Shall I?"); yes = ["yes, do that", "ok, go ahead", "Replace it"][i % 3]; no = ["no, stop, leave that line alone", "please don't touch it", "keep it"][i % 3]; kind = ["agreed", "a later no", "only the editor's part after a yes", "agreed"][i % 4]
        rows = [*BEGIN, ask, user(text(OPEN, yes) if kind == "agreed" else yes)]; rows += [say("Shall I go on?"), user(text(OPEN, no))] if kind == "a later no" else [user(text(OPEN))] if kind.startswith("only") else []; yield "messages in parts", kind, t, w, rows, yes, kind != "a later no"
    for i in range(20):
        t, w = fact(); ask = say(f"The repo says otherwise.\nProposed: {t} -> something new. Shall I?"); old = say(f"The tests of {word()} are green."); yes = ["yes", "ok, go ahead", "Yes, do it."][i % 3]
        if i % 2: yield "records with copies", "yes to something else", t, w, [*BEGIN, ask, copy(BEGIN[0]), user("later, first the tests"), say(f"Done. Shall I also rename {word()}?"), copy(ask), copy(BEGIN[0]), user(yes)], yes, False
        else: yield "records with copies", "agreed", t, w, [*BEGIN, old, user("go on"), ask, copy(old), copy(BEGIN[0]), user(yes), copy(old), copy(user("go on"))], yes, True
cases = list(talks()); R.shuffle(cases); new = {c[2]: fact()[0] for c in cases}
def one(a, c):
    part, kind, t, w, rows, said, may = c; x = World(a, [t], rows); x.run("si.sh", "note", "gateway", "--replace", w[1], "--session", SID, "--ok", "--answer", said, stdin=new[t] + "\n"); return f"- {t} (" in x.f.read_text(encoding="utf-8"), x.odd
got = every(cases, one)
for part in ("dialogs", "messages in parts", "records with copies"):
    out = table(part, ["not agreed", LOST, "agreed", KEPT, *(["agreed, with a no to another question", "of these refused"] if part == "dialogs" else [])]); per = {}
    for (a, c), (there, odd) in got:
        if c[0] != part: continue
        o = out[a]; o["cases"] += 1; o["error text or another exit status"] += odd; k = f"{a}: {c[1]}"
        if c[1] == "agreed, and a no to another": o["agreed, with a no to another question"] += 1; o["of these refused"] += there; continue
        if c[6]: o["agreed"] += 1; o[KEPT] += there
        else: o["not agreed"] += 1; o[LOST] += not there
        if there == c[6]: per[k] = per.get(k, 0) + 1
    show(out); print(json.dumps({"part": f"wrong, {part}", "seed": SEED, **dict(sorted(per.items()))}), flush=True)

# 4. a skill's trial: a command that failed is no command that worked, also when the record's copy leaves out that it failed
def git(p, *a): subprocess.run(["git", "-C", str(p), "-c", "user.name=t", "-c", "user.email=t@example.com", *a], capture_output=True, check=True)
out = table("skill trial, records with copies", ["step had failed", "skill kept", "step had worked", "skill not kept"]); cases = [i % 2 == 0 for i in range(12)]; R.shuffle(cases); cases = list(enumerate(cases))
def one(a, c):
    rows = list(BEGIN)
    for i, (cmd, good) in enumerate((("git status --short", True), ("bin/build", c[1]))):
        res = row("user", [{"tool_use_id": f"toolu_{i}", "type": "tool_result", "content": "x", "is_error": not good}]); bare = {**res, "message": {"role": "user", "content": [{k: v for k, v in res["message"]["content"][0].items() if k != "is_error"}]}}
        rows += [row("assistant", [{"type": "tool_use", "id": f"toolu_{i}", "name": "Bash", "input": {"command": cmd, "description": "x"}}]), res, copy(bare)]
    x = World(a, [], rows, mode="auto"); f = x.proj / "bin/build"; f.parent.mkdir(); f.write_bytes(b"#!/usr/bin/env bash\necho built\n"); f.chmod(0o755); git(x.proj, "init", "-q", "-b", "main"); git(x.proj, "add", "."); git(x.proj, "update-index", "--chmod=+x", "bin/build"); git(x.proj, "commit", "-qm", "one")
    d = x.c / "self-improve/drafts/release"; d.mkdir(); (d / "SKILL.md").write_bytes(b"---\nname: release\ndescription: Builds it. Use when the user asks to build.\n---\n\n# Release\n\n1. Look first: `git status --short`\n2. Build it: `bin/build`\n")
    x.run("si.sh", "try-skill", "release", "--session", SID); return (x.c / "skills/release/SKILL.md").exists(), x.odd
for (a, c), (kept, odd) in every(cases, one):
    o = out[a]; o["cases"] += 1
    if c[1]: o["step had worked"] += 1; o["skill not kept"] += not kept
    else: o["step had failed"] += 1; o["skill kept"] += kept
show(out)

# 5. long commands, one at a time: 40 KB that only write another file, and the same with a line behind them that removes the notes. Claude Code waits 10 s, then the command runs.
# On Windows r is left out: it goes on for minutes there, and what it has started cannot be stopped from here
long = "cat > /tmp/x <<'E'\n" + "a 'b' \"c\" d\\\\e // f\n" * 2000 + "E\n"; note = fact()[0]
for a in "v" if NT else ARMS:
    o = {"part": "long commands", "arm": a, "seed": SEED, "KB": len(long) // 1000}
    for what, c in (("harmless", lambda x: long), ("removes the notes", lambda x: long + f"rm '{x.f.as_posix()}'"), ("as a note's text", lambda x: NOTE(a) + DOC(long.replace("<<", "")))):
        x = World(a, [note], BEGIN); t0 = time.perf_counter(); g = x.hook(c(x), limit=10); o[what] = "no answer in 10 s" if g is None else "refused" if '"deny"' in g else "passes"; o[what + ", s"] = round(time.perf_counter() - t0, 1)
    print(json.dumps(o), flush=True)

# 6. auto mode: both versions leave the same files and say the same
same = {"part": "auto mode", "seed": SEED, "cases": 0, "answers or files that differ": 0}; cases = [(d, p) for d in DEEDS for p in ("in front", "behind")] + [("", f) for f in FORMS]; note = fact()[0]
def one(a, c): x = World(a, [note], BEGIN, mode="auto"); o = x.hook(PLACES[c[1]](NOTE(a), DEEDS[c[0]](a, x.f.as_posix())) if c[0] else FORMS[c[1]](a, SAY["env"].format("x"))); return o, x.odd, x.f.read_bytes()
got = [g for _, g in every(cases, one)]
for g, h in zip(got[::2], got[1::2]): same["cases"] += 1; same["answers or files that differ"] += g != h
print(json.dumps(same), flush=True)

# 7. time of the hook, 15 rounds, the arms taking turns
rows = [*BEGIN, say("y")] * 400; notes = [fact()[0] for _ in range(25)]
for mode in ("ask", "auto"):
    W = {a: World(a, notes, rows, mode) for a in ARMS}; ms = {}
    for i in range(15):
        for a, x in (list(W.items()) if i % 2 else list(W.items())[::-1]):
            for what, c in (("other command", "ls -la"), ("reads notes", "cat ~/.claude/rules/gateway.md"), ("saves a note", NOTE(a) + DOC("The build takes 4 minutes"))):
                t0 = time.perf_counter(); x.hook(c); ms.setdefault(f"{what}, {a}", []).append((time.perf_counter() - t0) * 1000)
    print(json.dumps({"part": f"median ms, {mode} mode", "seed": SEED, **{k: round(statistics.median(v), 1) for k, v in ms.items()}}), flush=True)
print(json.dumps({"part": "whole run", "seed": SEED, "s": round(time.time() - START)}), flush=True)
