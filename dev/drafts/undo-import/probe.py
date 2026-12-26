#!/usr/bin/env python3
"""Experiment 361: probe.py <plugin b> <plugin v>, with SEED. An import from several files is a change for each file; the reply has to name every undo that takes it back.
b is the plugin without the sentence, v has it. Every command of a random series runs in both from the same files, at the same path; the series goes on from what v left.
No model; made-up homes, repos and notes. It judges its conditions itself and ends with 1 when one does not hold.

1 v: after an import that saved from two files or more the reply has the sentence, with the right number of changes; the undos it names, one after the other, give the notes files as they were, byte for byte.
  After an import from one file, or one that saved nothing, there is no such sentence, and one undo is enough
2 b: one undo after an import from several files leaves some of it, and no reply says so
3 everything else is the same in b and v: every byte in the home and the repo, the history included, and every reply without the sentence
4 one line corrected since: the named undos still take back every other file's lines
5 another session saves between two files of an import (a real race): the named undos take back the whole import and nothing of the other session
6 a history that cannot be written: the same notes and the same reply in b and v but for the sentence
7 enough of each was seen"""
import collections, os, random, re, shutil, subprocess, sys, tempfile, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ARMS = dict(zip("bv", (Path(x).resolve() for x in sys.argv[1:3]))); SEED = int(os.environ.get("SEED", "1")); NT = os.name == "nt"
BASH = os.environ.get("TEST_BASH", r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"); WORKERS = max(2, os.cpu_count() or 2)
SERIES = int(os.environ.get("SERIES", "4" if NT else "16")); STEPS = int(os.environ.get("STEPS", "14")); RACES = int(os.environ.get("RACES", "12" if NT else "24"))
top = Path(tempfile.mkdtemp(prefix="imp ")).resolve(); wrong = []; HEAD = "<!-- managed by self-improve -->\n"; SAY = re.compile(r"Say so in half a sentence: this import is (\d+) changes, one for each file\. When the user wants it undone, run all of these, one after the other: (undo [^.]*)\. A single undo takes back one file only\.\n"); 
NAMES = [".cursorrules", ".cursor/rules/a.mdc", ".cursor/rules/(b) c.mdc", ".github/instructions/x.instructions.md", ".github/copilot-instructions.md", "AGENTS.md"]
def hold(what, good, told=""):
    print(("ok   " if good else "FAIL ") + f"{what} | {str(told)[:1500]}", flush=True); good or wrong.append(what)

class World:
    def __init__(self, name, r):
        self.t = top / name; self.now = self.t / "now"; self.h = self.now / "home"; self.c = self.h / ".claude"; self.proj = self.now / "proj"; self.r = r; self.n = 0
        (self.c / "self-improve").mkdir(parents=True); self.proj.mkdir(); (self.c / "self-improve/settings.md").write_bytes(f"mode: {r.choice(['auto', 'auto', 'ask']) if name[-1] in '13579' else 'auto'}\nloaded_notes: {r.choice([600, 60000])}\n".encode())
        if r.random() < .5: (self.c / "rules").mkdir(); (self.c / "rules/aa.md").write_bytes(f"{HEAD}# Mine\n- H0 by hand (2026-10, told by user)\n\nA sentence of my own.\n".encode())
    def rules(self, files):      # new rule files, some lines in two of them
        for f in NAMES: (self.proj / f).unlink(missing_ok=True)
        both = f"R{self.n} stands in two files"
        for f in self.r.sample(NAMES, files):
            some = []
            for _ in range(self.r.randint(1, 3)): self.n += 1; some.append(f"R{self.n} holds for this thing")
            if self.r.random() < .4: some.insert(0, both)
            (self.proj / f).parent.mkdir(parents=True, exist_ok=True); (self.proj / f).write_bytes("".join(f"- {x}\n" for x in some).encode())
    def si(self, arm, *a, facts=""):
        e = {**{k: v for k, v in os.environ.items() if not k.startswith("CLAUDE") and k != "HOME"}, "HOME": self.h.as_posix(), "USERPROFILE": str(self.h), "CLAUDE_PLUGIN_ROOT": ARMS[arm].as_posix(), "SELF_IMPROVE_TODAY": "2026-12-08"}
        q = subprocess.run([BASH, (ARMS[arm] / "hooks/si.sh").as_posix(), *a], input=facts.encode(), capture_output=True, env=e, cwd=self.proj)
        return (q.stdout + (b"\nSTDERR " + q.stderr if q.stderr else b"")).decode("utf-8", "replace").replace("\r\n", "\n")
    def notes(self):      # by topic: a topic may move between the two folders, and the index of the second follows. A CLAUDE.local.md that an import made stays, without a note in it
        got = {f.name: f.read_bytes() for d in (self.c / "rules", self.c / "self-improve/notes") if d.exists() for f in d.glob("*.md") if not f.name.startswith("self-improve-")}
        f = self.proj / "CLAUDE.local.md"; t = f.read_bytes() if f.exists() else b""
        if t.strip() not in (b"", b"@AGENTS.md"): got[f.name] = t
        return got
    def all(self):
        return {f.relative_to(self.now).as_posix(): f.read_bytes() for f in sorted(self.now.rglob("*")) if f.is_file()}
    def hist(self): f = self.c / "self-improve/history.md"; return f.read_text(encoding="utf-8").split("\n") if f.exists() else []
    def ids(self): return [int(l[1:].split()[0]) for l in self.hist() if l.startswith("@")]
    def keep(self, name): shutil.rmtree(self.t / name, True); shutil.copytree(self.now, self.t / name)
    def back(self, name): shutil.rmtree(self.now); shutil.copytree(self.t / name, self.now)
    def pick(self):      # the list, and a choice from it: its key, the numbers, and from how many files they are
        out = self.si("v", "import"); at = {}; f = ""
        for l in out.split("\n"):
            if m := re.match(r"(\S.*), lines: \d+", l): f = m[1]
            elif m := re.match(r"  (\d+)\. ", l): at[m[1]] = f
        some = sorted(self.r.sample(sorted(at), self.r.randint(max(1, len(at) - 3), len(at))), key=int) if at else []
        return (re.findall(r"--list (\d+) --ok", out) or [""])[-1], ",".join(some)

def sources(out, w):      # from how many files an import saved: each has its own check in the note
    said = [l[7:].split(" -> ")[0] for l in out.split("\n") if l.startswith("Saved: ")]; text = b"\n".join(w.notes().values()).decode()
    return len({m[1] for l in text.split("\n") for m in [re.search(r"check: `([^`]*)`\)", l)] if m and any(l.startswith(f"- {s} (") for s in said)}), len(said)

def series(seed):
    r = random.Random(f"series {seed}"); w = World(f"s{seed}", r); C = collections.Counter(); bad = []
    def told():
        return re.findall(r"^- (\w+ [^(\n]*?) \(", "\n".join(v.decode() for v in w.notes().values()), re.M)
    def twice(*a, facts=""):      # the command in both arms from the same files; leaves what v made
        w.keep("start"); got = {}
        for arm in "bv":
            if arm == "v": w.back("start")
            out = w.si(arm, *a, facts=facts); got[arm] = (out, w.all())
            if arm == "b": w.keep("b")
        C["commands"] += 1; B, V = got["b"], got["v"]
        if B[0] != SAY.sub("", V[0]) or "STDERR" in V[0]: bad.append(("3 reply", seed, a, B[0][-500:], V[0][-500:]))
        x, y = B[1], V[1]
        if x != y: bad.append(("3 files", seed, a, [k for k in {**x, **y} if x.get(k) != y.get(k)]))
        return V[0]
    for step in range(STEPS):
        k = r.random(); have = told(); where = r.choice(["aa", "bb", f"new{step}", "repo"])
        if k < .22: w.n += 1; twice("note", where, "--ok", "--asked", facts=f"F{w.n} is a fact\n" + (f"G{w.n} is one more\n" if r.random() < .3 else ""))
        elif k < .32 and have: w.n += 1; twice("note", where, "--ok", "--replace", r.choice(have), facts=f"F{w.n} is the new wording")
        elif k < .42 and have: twice("note", where, "--ok", "--remove", r.choice(have))
        elif k < .50: twice("undo")
        elif k < .54: twice("history", "20")
        else:
            w.rules(r.randint(1, 5)); key, pick = w.pick()
            if not pick: continue
            before = w.notes(); start = max(w.ids(), default=0); w.keep("before"); out = twice("import", "save", where, pick, "--list", key, "--ok"); w.keep("v"); after = w.notes(); n, lines = sources(out, w); C["imports"] += 1; C[f"from {n} files"] += 1; say = SAY.findall(out)
            if lines + out.count("Not saved: number ") + out.count("Already saved, nothing written: ") != len(pick.split(",")) or f". Saved: {lines}." not in out: bad.append(("1 not all saved", seed, out[-500:]))
            made = sorted({i for i in w.ids() if i > start}, reverse=True); named = [int(x) for x in re.findall(r"\d+", say[0][1])] if say else []
            if len(say) != (n > 1) or (say and (int(say[0][0]) != n or named != made)): bad.append(("1 sentence", seed, step, n, made, out[-400:]))
            if not lines: continue
            C["into a new file"] += len(after) > len(before); C["into the repo"] += where == "repo"
            w.si("b", "undo"); fault = w.notes() != before; C["b: undo left some"] += fault
            if fault != (n > 1): bad.append(("2 b", seed, step, n, fault))
            w.back("v"); u = "".join(w.si("v", "undo", str(x)) for x in named or [""])
            if w.notes() != before or u.count("Undone: ") != lines: bad.append(("1 undo", seed, step, u, w.notes(), before))
            w.back("v"); one = r.choice([l[7:].split(" -> ")[0] for l in out.split("\n") if l.startswith("Saved: ")])
            x = w.si("v", "note", where, "--ok", "--asked", "--replace", one, facts="C1 is a correction") if n > 1 and "mode: auto" in (w.c / "self-improve/settings.md").read_text() else ""
            if "Saved:" in x:
                C["corrected since"] += 1; u = [w.si("v", "undo", str(x)) for x in named]; no = [y for y in u if y.startswith("Not undone: ")]; here = lambda t: collections.Counter(l for v in t.values() for l in v.decode().split("\n") if l.startswith("- "))
                more = here(w.notes()) - here(before); same = [y for y in more if "C1 is a correction" not in y]; at = [re.search(r"check: `([^`]*)`\)", l) for l in here(after) if l.startswith(f"- {one} (")]; at = {m[1] for m in at if m}
                if len(no) != 1 or f'"{one}" is not in ' not in no[0] or sum("C1 is" in y for y in more) != 1 or any(f"check: `{a}`)" not in y for y in same for a in at): bad.append(("4 the other files", seed, step, one, u, more))
            w.back("v" if r.random() < .7 else "before")
    shutil.rmtree(w.t, True); return C, bad

def race(seed):
    r = random.Random(f"race {seed}"); w = World(f"r{seed}", r); C = collections.Counter(); bad = []; (w.c / "self-improve/settings.md").unlink(); w.rules(5); key, pick = w.pick(); before = w.notes(); done = threading.Event(); replies = []
    def other():
        i = 0
        while not done.is_set() and i < 80: i += 1; replies.append(w.si("v", "note", "aa", "--ok", facts=f"O{i} is from another session")); done.wait(r.random() * .25)
    t = threading.Thread(target=other); t.start(); out = w.si("v", "import", "save", "aa", pick, "--list", key, "--ok"); done.set(); t.join(); C["races"] += 1
    if any("Saved: O" not in x for x in replies) or f"Saved: {len(pick.split(','))}." not in out: return C + collections.Counter(["races with a refused save"]), bad
    H = w.hist(); own = {}      # which change holds what: by the history itself
    for a, b in zip(H, H[1:]):
        if a.startswith("@"): own.setdefault(int(a[1:].split()[0]), set()).add("other" if b.startswith("+- O") else "import")
    mine = sorted((i for i, x in own.items() if "import" in x), reverse=True); named = [int(x) for x in re.findall(r"undo (\d+)", out)]
    if any(len(x) > 1 for x in own.values()): bad.append(("5 one change of two sessions", seed, own))
    if named != (mine if len(mine) > 1 else []) or bool(SAY.search(out)) != (len(mine) > 1): bad.append(("5 named", seed, named, mine, out[-400:]))
    C["another session in between"] += len(mine) > 1 and mine[0] - mine[-1] >= len(mine)
    for i in mine: w.si("v", "undo", str(i))
    old = before.get("aa.md", f"{HEAD}# Aa: how we use it\n".encode()).decode(); want = old + "".join(l[1:] + "\n" for l in H if l.startswith("+- O"))
    if w.notes().get("aa.md", b"").decode() != want: bad.append(("5 what is left", seed, w.notes(), want))
    shutil.rmtree(w.t, True); return C, bad

def closed(seed):      # the history leads to a folder that is not there, so writing it fails, for root too
    w = World(f"c{seed}", random.Random(f"closed {seed}")); w.rules(4); key, pick = w.pick(); (w.c / "self-improve/history.md").symlink_to(w.t / "nowhere/history.md"); w.keep = lambda n: shutil.copytree(w.now, w.t / n, symlinks=True); w.keep("start"); got = []
    for arm in "bv":
        out = w.si(arm, "import", "save", "aa", pick, "--list", key, "--ok"); got.append((out, w.notes())); shutil.rmtree(w.now); shutil.copytree(w.t / "start", w.now, symlinks=True)
    got[1] = (SAY.sub("", got[1][0]), got[1][1]); return got[0] == got[1] and f"Saved: {len(pick.split(','))}." in got[1][0], got

try:
    with ThreadPoolExecutor(WORKERS) as ex:
        S = list(ex.map(series, range(SEED * 1000, SEED * 1000 + SERIES))); Q = [] if NT else list(ex.map(closed, range(SEED * 1000, SEED * 1000 + 4)))      # Windows makes links only with special rights
    with ThreadPoolExecutor(max(1, WORKERS // 2)) as ex: R = list(ex.map(race, range(SEED * 1000, SEED * 1000 + RACES)))
    C = sum((c for c, _ in S + R), collections.Counter()); bad = [x for _, b in S + R for x in b]; print(f"seed {SEED}:", dict(sorted(C.items())))
    many = sum(v for k, v in C.items() if re.match(r"from [2-9]", k))
    for n, what in ((1, "v: the reply names every undo of an import from several files, and those take back all of it"), (2, "b: one undo leaves some of every import from several files, and of no other"), (3, "everything else is the same in b and v"), (4, "a line corrected since: the other files' lines go all the same"), (5, "another session in between: the named undos take back the import and nothing else")):
        b = [x for x in bad if x[0].startswith(str(n))]; hold(f"{n} {what}", not b, f"{len(b)} wrong {b[:2] if b else ''}")
    hold("6 a history that cannot be written: the same in b and v", all(g for g, _ in Q), next((x for g, x in Q if not g), f"{len(Q)} imports"))
    hold("7 enough of each was seen", many >= 8 and C["b: undo left some"] == many and C["corrected since"] >= 5 and C["another session in between"] >= 3 and C["into a new file"] >= 3 and C["into the repo"] >= 3, "")
finally: shutil.rmtree(top, True)
print("wrong: " + "; ".join(wrong) if wrong else "all conditions hold"); sys.exit(bool(wrong))
