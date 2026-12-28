#!/usr/bin/env python3
"""After the count of 371, not part of it: can the released plugin lose notes when it is stopped while it writes? released.py <plugin> <plugin>, with SEED, SHELL_ONLY and MINUTES. The first part is probe.py: probe.py <plugin b> <plugin v>, with SEED. An undo that is cut short can be finished, and undo stays as exact as it was.
b is the plugin without the repair, v has it. SHELL_ONLY=5.1 or 7 runs the PowerShell part of the plugin in place of bash. No model; made-up homes, repos and notes. It judges its conditions itself and ends with 1 when one does not hold.

1 v: an undo is killed at a random moment (SIGKILL; on Windows the process is ended), and in bash also right before single commands of the part that writes, drawn all through it. After it the notes are as before or as after the undo,
  never in between. The same undo asked for again ends where one that was not stopped ends, byte for byte, history included; and the undo of it gives back what was there
2 b: the same kills leave a half, and over several topics one that the same undo cannot finish
3 random series of saves, corrections, removals, undos, undos of a number and the history: every reply and every byte in the home and the repo is the same in b and v. New against 364, since undo meets them on this base: sync on with wordings
  that it does not share (the sentence of 360), notes that go on in an indented line (366), and a topic that lies in both notes folders
4 a change of three topics under one number (a moved settings folder makes such), stopped while it writes: the next command, the same undo or a save, finds or makes it whole, history included, and what was changed by hand after the stop stays
5 the undo of one line takes at most 1.25 times as long, that of 60 lines at most 1.05 times, as the median of pairs that start with b and v by turns
6 enough of each was seen
7 one of the three files cannot be written (Windows: held open by another program, readable; elsewhere: mv and rm fail for it): the undo names it, and while it waits no undo takes back anything, a save to another topic
  works and one to that file is refused; once it is free the next undo finishes the first one and only that. When it is the very first file nothing changes at all. Not with PowerShell on Linux"""
import collections, os, random, re, shutil, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ARMS = dict(zip("bv", (Path(x).resolve() for x in sys.argv[1:3]))); SEED = int(os.environ.get("SEED", "1")); NT = os.name == "nt"; PS = os.environ.get("SHELL_ONLY", "")
BASH = os.environ.get("TEST_BASH", r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"); WORKERS = max(2, os.cpu_count() or 2); SMALL = NT or PS
SERIES = int(os.environ.get("SERIES", "16")); STEPS = int(os.environ.get("STEPS", "14")); KILLS = int(os.environ.get("KILLS", "36" if SMALL else "72")); PAIRS = int(os.environ.get("PAIRS", "12" if SMALL else "30"))
top = Path(tempfile.mkdtemp(prefix="cut ")).resolve(); wrong = []; MARK = "<!-- managed by self-improve -->"
def hold(what, good, told=""):
    print(("ok   " if good else "FAIL ") + f"{what} | {str(told)[:1500]}", flush=True); good or wrong.append(what)
# a copy of v that ends itself right before the CUT-th command of the part that writes
if not PS:
    cutter = top / "cutter"; shutil.copytree(ARMS["v"], cutter); f = cutter / "hooks/lib/history.sh"; t = f.read_text(encoding="utf-8"); assert t.count("\n  local line to=()\n  for (( i = 0; i < ${#TO[@]}") == 1
    f.write_bytes(t.replace("\n  local line to=()\n  for (( i = 0; i < ${#TO[@]}", """
  CUTS=0; set -T; trap 'CUTS=$((CUTS + 1)); [ "${CUT:-0}" != 0 ] || echo $CUTS > "$HOME/../cuts"; [ "$CUTS" != "${CUT:-0}" ] || kill -9 $$' DEBUG
  local line to=()
  for (( i = 0; i < ${#TO[@]}""").replace("\n  undo_mend now || {", "\n  [ \"${CUT:-0}\" != 0 ] || cp \"$HOME/../cuts\" \"$HOME/../beg\"; undo_mend now; line=$?; [ \"${CUT:-0}\" != 0 ] || cp \"$HOME/../cuts\" \"$HOME/../mid\"; [ $line = 0 ] || {").replace("\n  undo_drop; note_unlock ", "\n  undo_drop; trap - DEBUG; note_unlock ").encode()); ARMS["c"] = cutter

class Held:      # another program has the file open: it can be read, but not replaced or deleted
    def __init__(self, w, f): self.w, self.f = w, f
    def __enter__(self):
        if NT:
            import ctypes
            from ctypes import wintypes
            k = ctypes.WinDLL("kernel32", use_last_error=True); k.CreateFileW.restype = wintypes.HANDLE; k.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]; k.CloseHandle.argtypes = [wintypes.HANDLE]
            self.k, self.h = k, k.CreateFileW(str(self.f), 0x80000000, 1, None, 3, 0, None); assert self.h not in (None, wintypes.HANDLE(-1).value), ctypes.get_last_error()
        else:
            b = self.w.t / "bin"; b.mkdir(exist_ok=True)
            for x in ("mv", "rm"): (b / x).write_text(f'#!/bin/bash\nfor a; do [[ $a != */"$HELD" ]] || exit 1; done\nexec {shutil.which(x)} "$@"\n'); (b / x).chmod(0o755)
            self.w.env = {"PATH": f"{b}:{os.environ['PATH']}", "HELD": self.f.name}
    def __exit__(self, *a): self.k.CloseHandle(self.h) if NT else self.w.env.clear()

class World:
    def __init__(self, name, r, form=("", "")):
        self.t = top / name; self.now = self.t / "now"; self.h = self.now / "home"; self.c = self.h / ".claude"; self.proj = self.now / "proj"; self.r = r; self.n = 0; self.env = {}
        (self.c / "self-improve").mkdir(parents=True); (self.c / "rules").mkdir(); self.proj.mkdir(); subprocess.run(["git", "init", "-q", str(self.proj)], check=True, capture_output=True)
        (self.c / "self-improve/settings.md").write_bytes(f"mode: {r.choice(['auto', 'auto', 'ask'])}\nloaded_notes: {r.choice([600, 60000])}\nsecret_guard: {r.choice(['on', 'on', 'off'])}\n".encode())
        if form is not None:
            x = f"{MARK}\n# Aa: mine\n\nWords of my own.\n- H0 by hand (2026-10, told by user)\n- H1 by hand (2026-10, told by user)\n\n## More\n- H2 by hand (2026-10, told by user)" + r.choice(["", "\n", "\n\nlast words"]); y = x.replace("\n", "\r\n") if r.random() < .4 else x
            f = self.c / "rules/aa.md"
            if r.random() < .2 and not NT: (self.h / "dots").mkdir(); (self.h / "dots/aa.md").write_bytes(y.encode()); f.symlink_to("../../dots/aa.md")
            else: f.write_bytes((b"\xef\xbb\xbf" if r.random() < .3 else b"") + y.encode())
    def start(self, arm, a, cut=0):
        e = {**{k: v for k, v in os.environ.items() if not k.startswith("CLAUDE") and k != "HOME"}, "HOME": self.h.as_posix(), "USERPROFILE": str(self.h), "CLAUDE_PLUGIN_ROOT": ARMS[arm].as_posix(), "SELF_IMPROVE_TODAY": "2026-12-08", "CUT": str(cut), **self.env}
        cmd = [{"5.1": "powershell", "7": "pwsh"}[PS], "-NoProfile", *(["-ExecutionPolicy", "Bypass"] if NT else []), "-File", str(ARMS[arm] / "hooks/win/si.ps1")] if PS else [BASH, (ARMS[arm] / "hooks/si.sh").as_posix()]
        return subprocess.Popen([*cmd, *a], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=e, cwd=self.proj, start_new_session=not NT)
    def si(self, arm, *a, facts="", cut=0):
        o, e = self.start(arm, a, cut).communicate(facts.encode()); return (o + (b"\nSTDERR " + e if e and not cut else b"")).decode("utf-8", "replace").replace("\r\n", "\n")
    def mark(self): return [(f.name, f.stat().st_mtime_ns, f.stat().st_size) for f in sorted((self.c / "rules").glob("*.md"))]
    def kill(self, arm, after, *a, seen=None):      # ended after so many seconds, with all it had started; with seen: that long after it began to write, b its first notes file, v what lies beside the notes
        old = self.mark(); p = self.start(arm, a); p.stdin.close()
        while seen and p.poll() is None:
            try:
                if (self.mark() != old) if seen == "b" else (self.c / "self-improve/undo.0").exists() or (self.c / "self-improve/undo.to").exists(): break
            except OSError: break      # just being replaced
        time.sleep(after)
        if NT: subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True); PS or time.sleep(.3)      # taskkill can miss a child that Git Bash was just starting; it ends by itself
        else:
            try: os.killpg(p.pid, 9)
            except (ProcessLookupError, PermissionError): pass      # it had ended by itself: macOS says "not permitted" then
        p.wait(30); p.stdout.close(); p.stderr.close()
        for i in range(0 if NT else 200):      # until nothing of it is left: on macOS a child outlived the first signal and took the lock later
            try: os.killpg(p.pid, 9)
            except ProcessLookupError: break
            except PermissionError: pass
            time.sleep(.02)
        self.free()
    def free(self): (self.c / "self-improve/note.lock").unlink(missing_ok=True)      # a lock that a killed command left is taken over after a minute, by rules this experiment is not about
    def notes(self):
        got = {f.name: f.read_bytes() for d in (self.c / "rules", self.c / "self-improve/notes") if d.exists() for f in d.glob("*.md") if not f.name.startswith("self-improve-")}; f = self.proj / "CLAUDE.local.md"
        if f.exists() and f.read_bytes().strip(): got["repo"] = f.read_bytes()
        return got
    def hist(self): f = self.c / "self-improve/history.md"; return f.read_bytes() if f.exists() else b""
    def all(self): return {f.relative_to(self.now).as_posix(): f.read_bytes() for f in sorted(self.now.rglob("*")) if f.is_file() and ".git/" not in f.as_posix() and "/.cache/" not in f.as_posix() and "/AppData/" not in f.as_posix()}      # but for what PowerShell 7 keeps for itself
    def keep(self, name): shutil.rmtree(self.t / name, True); shutil.copytree(self.now, self.t / name, symlinks=True)
    def back(self, name):
        for i in range(40):      # on Windows a child of a killed Git Bash can have the folder open for a moment longer
            try: shutil.rmtree(self.now); break
            except FileNotFoundError:
                if not self.now.exists(): break
            except OSError:
                if not NT or i == 39: raise
            time.sleep(.25)
        shutil.copytree(self.t / name, self.now, symlinks=True)

def series(seed):
    r = random.Random(f"series {seed}"); w = World(f"s{seed}", r); C = collections.Counter(); bad = []; on = not PS and seed % 2 == 0      # half of the series, not by chance, so that enough of each is seen
    if on: (w.h / "shared").mkdir(); f = w.c / "self-improve/settings.md"; f.write_bytes(f.read_bytes().replace(b"mode: ask", b"mode: auto") + b"sync_folder: ~/shared\n"); f = w.c / "self-improve/sync/state.txt"; f.parent.mkdir(); f.write_bytes(b""); os.utime(f, (time.time() + 9e6,) * 2)      # in step until long from now, so that no sync starts beside the commands
    f = w.c / "rules/aa.md"; x = f.read_bytes(); long = seed % 4 in (1, 2); e = b"\r\n" if b"\r\n" in x else b"\n"
    if long: f.write_bytes(x.replace(b"- H1 by hand (2026-10, told by user)", b"- H1 by hand" + e + b"  and it goes on here (2026-10, told by user)"))
    def told(where): return [l[2:].split(" (20")[0] for v in w.notes().values() for l in v.decode().replace("\r", "").split("\n") if l.startswith("- ")]
    for step in range(STEPS):
        k = r.random(); have = told(None); where = r.choice(["aa", "aa", "bb", "cc", "repo"]); facts = ""; w.n += 1; both = w.c / "self-improve/notes/bb.md"
        if r.random() < .4 and (w.c / "rules/bb.md").exists() and not both.exists(): both.parent.mkdir(exist_ok=True); both.write_bytes(f"{MARK}\n# Bb: here too\n\n- G{w.n} lies in the other folder (2026-10, told by user)\n".encode()); C["in both folders"] += 1
        if k < .30 or not have: a = ("note", where, "--ok", "--asked"); facts = "".join(f"F{w.n}x{i} is a fact 🙂 `x` $HOME \\b\n" for i in range(r.choice([1, 2, 3, 9])))
        elif k < .33: a = ("note", where, "--ok", "--asked"); facts = f"F{w.n} plain\nkey ghp_" + "".join(r.choice("abcdefghijkmnpqrstuvwxyzABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(36)) + "\n"
        elif k < .45: a = ("note", where, "--ok", "--replace", r.choice(have)); facts = f"F{w.n} is the new wording\n" if not on or r.random() < .5 else f"F{w.n} stands in @~/notes/{w.n}.md\n"; C["corrected, sync on"] += on
        elif k < .57: a = ("note", where, "--ok", "--remove", r.choice(have))
        elif k < .77: a = ("undo",)
        elif k < .95: a = ("undo", str(r.randint(1, max(1, len(re.findall(rb"(?m)^@", w.hist()))))))
        else: a = ("history", "20")
        if on and step < 4: a, facts = ((("note", "cc", "--ok", "--asked"), "G shared\n"), (("note", "cc", "--ok", "--asked", "--replace", "G shared"), "G stands in @~/g.md\n"), (("note", "cc", "--ok", "--asked", "--replace", "G stands in"), "G shared again\n"), (("undo",), ""))[step]      # its undo puts back a wording that is not shared
        w.keep("start"); got = {}
        for arm in "bv":
            if arm == "v": w.back("start")
            out = w.si(arm, *a, facts=facts); got[arm] = (out, w.all())
        (bo, bf), (vo, vf) = got["b"], got["v"]; C[a[0]] += 1; C["undone lines"] += vo.count("Undone: "); C["refused undos"] += vo.startswith("Not undone"); C["undo tells of sync"] += a[0] == "undo" and "sync is on" in vo; C["undone, a long note there"] += long and "Undone: " in vo
        if bo != vo or "STDERR" in vo: bad.append(("3 reply", seed, a, bo[-500:], vo[-500:]))
        if bf != vf: bad.append(("3 files", seed, a, [(k, bf.get(k), vf.get(k)) for k in {**bf, **vf} if bf.get(k) != vf.get(k)][:2]))
    shutil.rmtree(w.t, True); return C, bad

def setup(seed, two=False):      # a home with a change to be undone: lines saved, a correction, a removal, or the undo of a save
    r = random.Random(f"kill {seed}"); w = World(f"k{seed}{two}", r, None if seed % 4 == 0 else ("", "")); (w.c / "self-improve/settings.md").write_bytes(b"mode: auto\n"); n = r.choice([2, 3, 8]) if seed % 3 else 20; where = r.choice(["aa", "aa", "bb", "repo"]); kind = ["save", "first", "undone", "replace", "remove", "save"][seed % 6]
    if two: w.si("b", "note", "dd", "--ok", "--asked", facts="OLD stands\n")      # an older change, which no undo here is about
    lines = "".join(f"K{i} stands\n" for i in range(n)); w.si("b", "note", where, "--ok", "--asked", facts=lines if kind != "save" or seed % 12 else "Z first\n")
    if kind == "save": w.si("b", "note", where, "--ok", "--asked", facts=lines.replace("K", "M"))
    if kind == "replace": w.si("b", "note", where, "--ok", "--asked", "--replace", "K1 stands", facts="K1 stands corrected")
    if kind == "remove": w.si("b", "note", where, "--ok", "--asked", "--remove", "K1 stands")
    if two:
        w.si("b", "note", "dd", "--ok", "--asked", facts=lines.replace("K", "D")); w.si("b", "note", "ee", "--ok", "--asked", facts="E stands\n"); f = w.c / "self-improve/history.md"; ids = [int(x) for x in re.findall(rb"(?m)^@(\d+) ", f.read_bytes())]
        f.write_bytes(re.sub(rb"(?m)^@(%d|%d) " % (max(ids), max(ids) - 1), b"@%d " % (max(ids) - 2), f.read_bytes()))
    want = str(max(int(x) for x in re.findall(rb"(?m)^@(\d+) ", w.hist())))
    if kind == "undone" and not two: w.si("b", "undo", want); want = str(int(want) + 1)
    return w, want, kind

def kills(seed):
    w, want, kind = setup(seed); r = w.r; C = collections.Counter([kind]); bad = []; was = w.notes(); w.keep("start")
    t = time.time(); out = w.si("v", "undo", want); took = time.time() - t; done, dh = w.notes(), w.hist(); w.keep("done"); assert out.startswith("Undone: "), out
    w.si("v", "undo", str(int(want) + 1)); again = w.notes()
    if again != was: bad.append(("1 the undo of a whole one", seed, kind, was, again))
    def after(how):      # what a stopped one left, and whether it can be finished
        n = w.notes(); C["stopped before", ] += n == was; C["stopped after", ] += n == done
        if n not in (was, done): bad.append(("1 half", seed, kind, how, n)); return
        o = w.si("v", "undo", want); e = w.notes(), w.hist()
        if e != (done, dh): bad.append(("1 not finished", seed, kind, how, o, e[0] == done, e[1][-300:], dh[-300:])); return
        w.si("v", "undo", str(int(want) + 1))
        if w.notes() != was: bad.append(("1 not brought back", seed, kind, how, w.notes(), was))
        if left := [f.name for f in (w.c / "self-improve").iterdir() if f.name.startswith("undo.") or f.name.endswith(".next")]: bad.append(("1 left behind", seed, how, left))
    for i in range(6 if PS else 3): w.back("start"); s = (r.random() if i < 3 else .5 + .5 * r.random()) * took * 1.05; w.kill("v", s, "undo", want); C["random kills"] += 1; after(f"after {s:.2f} s")
    for i in range(6 if PS else 2): w.back("start"); s = .06 * r.random(); w.kill("v", s, "undo", want, seen="v"); C["kills while it writes"] += 1; after(f"{s:.3f} s after it began to write")
    if not PS:
        w.back("start"); w.si("c", "undo", want); BEG, N, END = (int((w.now / x).read_text()) for x in ("beg", "mid", "cuts")); [(w.now / x).unlink() for x in ("beg", "mid", "cuts")]; C["commands that write"] += N; assert (w.notes(), w.hist()) == (done, dh)
        for cut in sorted({*r.sample(range(1, N + 1), min(N, 4 if NT else 8)), *r.sample(range(BEG, N + 1), min(N + 1 - BEG, 7 if NT else 14)), *r.sample(range(N + 1, END + 1), min(END - N, 2 if NT else 5))}):      # some all through it, and each of the last ones, among which the files change places
            w.back("start"); w.si("c", "undo", want, cut=cut); w.free(); C["cuts"] += 1; after(f"before command {cut} of {N}")
    for i in range(6 if PS else 2):
        w.back("start"); w.kill("b", 0 if i % 2 else (.3 + .65 * r.random()) * took, "undo", want, seen="b" if i % 2 else None); n = w.notes(); C["b kills"] += 1; C["b left a half"] += n not in (was, done)
    shutil.rmtree(w.t, True); return C, bad

def several(seed):      # one number, three topics; the last two files go away with the undo
    w, want, kind = setup(seed * 12 + 1, True); r = w.r; C = collections.Counter(); bad = []; was = w.notes(); w.keep("start"); w.si("b", "undo", want); done = w.notes(), w.hist()
    w.back("start"); t = time.time(); o = w.si("v", "undo", want); took = time.time() - t
    if (w.notes(), w.hist()) != done or not o.startswith("Undone: "): bad.append(("4 whole", seed, o))
    if PS: stops = [("random", (.4 + .6 * r.random()) * took) for _ in range(6)] + [("writing", .06 * r.random()) for _ in range(18)]
    else: w.back("start"); w.si("c", "undo", want); BEG, N, END = (int((w.now / x).read_text()) for x in ("beg", "mid", "cuts")); [(w.now / x).unlink() for x in ("beg", "mid", "cuts")]; stops = [("cut", c) for c in sorted(r.sample(range(BEG, N + 1), min(N + 1 - BEG, 20 if NT else 75)))] + [("cut", c) for c in sorted(r.sample(range(N + 1, END + 1), min(END - N, 4 if NT else 20)))]
    said = []
    for how, at in stops:
        w.back("start"); w.kill("v", at, "undo", want, seen="v" if how == "writing" else None) if how != "cut" else said.append(w.si("c", "undo", want, cut=at)); w.free(); n = w.notes(); through = "Undone: " in said[-1] if how == "cut" else w.hist() == done[1] and not (w.c / "self-improve/undo.to").exists(); C["several topics, stopped"] += 1; C["several topics, half on the disk"] += n not in (was, done[0])
        k = r.random()
        if k < (.6 if PS else .35) and not through:      # undo without a number, when the reply had not come yet: it is done or finished, and the older note stays, named or not
            o = w.si("v", "undo"); C["several topics, plain undo next"] += 1; C["several topics, plain undo finished it"] += "cut short before" in o
            if (w.notes(), w.hist()) != done or "Undone: " not in o or "OLD stands" in o: bad.append(("4 plain undo", seed, how, at, o, w.notes() == done[0]))
        elif k < .75:      # the same undo again ends as one that was not stopped, and the undo of it gives all back
            o = w.si("v", "undo", want); e = w.notes(), w.hist(); w.si("v", "undo", str(int(want) + 1)); a = w.notes()
            if e != done or a != was: bad.append(("4 stopped", seed, how, at, o, e[0] == done[0], e[1] == done[1], a == was))
        else:      # a save comes next: all or nothing is there, and the new line
            o = w.si("v", "note", "zz", "--ok", "--asked", facts="Next one\n"); a = w.notes(); z = a.pop("zz.md", b""); undone = w.hist().count(b" %s " % want.encode() + b"dd\n") > 0; C["several topics, a save next"] += 1
            if b"- Next one" not in z or a not in (was, done[0]) or (a == done[0]) != undone: bad.append(("4 save next", seed, how, at, o, a == was, a == done[0], undone))
    for i in range(6):      # b: the same undo again does not finish it
        w.back("start"); w.kill("b", *((0,) if i % 2 else ((.3 + .6 * r.random()) * took,)), "undo", want, seen="b" if i % 2 else None); w.si("b", "undo", want); C["several topics, b"] += 1; C["several topics, b stuck"] += w.notes() != done[0]
    if PS and NT:      # a stop between two files, made sure of: the second one is held, so the undo tries again and again
        for i in range(6):
            w.back("start")
            with Held(w, w.c / "rules/dd.md"): w.kill("v", .1 + 1.2 * r.random(), "undo", want, seen="b")
            n = w.notes(); C["several topics, half on the disk"] += n not in (was, done[0]); o = w.si("v", "undo", *((want,) if i % 2 else ())); C["several topics, stopped between two files"] += 1; C["several topics, plain undo next"] += i % 2 == 0
            if (w.notes(), w.hist()) != done or "OLD stands" in o: bad.append(("4 between two files", seed, i, o))
    if NT or not PS:
        for name in ["ee.md", "dd.md", next(k for k in was if k not in ("dd.md", "ee.md") and was[k] != done[0].get(k))]:
            w.back("start"); f = w.proj / "CLAUDE.local.md" if name == "repo" else next(x for x in (w.c / "rules" / name, w.c / "self-improve/notes" / name) if x.exists()); C["held"] += 1; topic = name.replace(".md", "")
            with Held(w, f):
                o = w.si("v", "undo", want)
                if name == "ee.md":
                    if "Undone: " in o or (w.notes(), w.hist()) != (was, (w.t / "start/home/.claude/self-improve/history.md").read_bytes()): bad.append(("7 first file", seed, o))
                    continue
                n = w.notes(); C["held, others done"] += n not in (was, done[0]); o2, o3 = w.si("v", "undo"), w.si("v", "undo", "1"); same = w.notes() == n
                s1, s2 = w.si("v", "note", "zz", "--ok", "--asked", facts="Next one\n"), w.si("v", "note", topic, "--ok", "--asked", facts="Into the held one\n")
                if "But not yet in " not in o or not o2.startswith("Not undone: an undo before") or not o3.startswith("Not undone: an undo before") or not same or "Saved: Next one" not in s1 or not s2.startswith("Not saved: "): bad.append(("7 held", seed, name, o, o2, o3, same, s1, s2)); continue
            o = w.si("v", "undo"); n = w.notes(); z = n.pop("zz.md", b"")
            if n != done[0] or b"- Next one" not in z or "cut short before" not in o or "OLD stands" in o or (w.c / "self-improve/undo.to").exists(): bad.append(("7 freed", seed, name, o, n == done[0]))
    # changed by hand after the stop: those words stay
    if not PS:
        for cut in sorted(r.sample(range(BEG, N), 6)):
            w.back("start"); w.si("c", "undo", want, cut=cut); w.free(); f = w.c / "rules/dd.md"
            if not f.exists(): continue
            f.write_bytes(f.read_bytes() + b"- by hand\n"); os.utime(f, (time.time() + 5,) * 2); w.si("v", "note", "zz", "--ok", "--asked", facts="Next one\n"); C["by hand after the stop"] += 1
            if not f.exists() or b"- by hand" not in f.read_bytes(): bad.append(("4 by hand", seed, cut))
    shutil.rmtree(w.t, True); return C, bad

def pace(n):
    w = World(f"pace{n}", random.Random(1), None); (w.c / "self-improve/settings.md").write_bytes(b"mode: auto\n"); w.si("b", "note", "aa", "--ok", "--asked", facts="kept\n"); w.si("b", "note", "aa", "--ok", "--asked", facts="".join(f"P{i} stands\n" for i in range(n))); w.keep("start"); T = {"b": [], "v": []}
    for i in range(PAIRS if n == 1 else max(4, PAIRS // 3)):
        for arm in ("bv", "vb")[i % 2]: w.back("start"); t = time.perf_counter(); o = w.si(arm, "undo"); T[arm].append(time.perf_counter() - t); assert o.count("Undone: ") == n, o
    m = statistics.median(v / b for v, b in zip(T["v"], T["b"])); return m, f"{n} lines: {m:.3f}, b {statistics.median(T['b']) * 1000:.0f} ms, v {statistics.median(T['v']) * 1000:.0f} ms, {len(T['b'])} pairs"

SAVES = {"save": (("note", "TOPIC", "--ok", "--asked"), "N1 is new\n"), "correction": (("note", "TOPIC", "--ok", "--asked", "--replace", "K1 stands"), "K1 stands corrected\n"), "undo": (("undo",), "")}
EXE = {"5.1": "powershell", "7": "pwsh"}[PS]
def files(w): return {f.relative_to(w.now).as_posix(): (f.stat().st_size, f.read_bytes()[-160:]) for f in sorted(w.now.rglob("*")) if f.is_file() and not re.search(r"(^|/)(\.git|AppData|\.cache)/", f.relative_to(w.now).as_posix())}
def look(f):      # the notes file as it is, a missing one told apart from an empty one
    try: return f.read_bytes()
    except FileNotFoundError: return None
def plugin(k):      # the plugin itself: an ordinary command on a file with the user's own words and 16 notes, ended while it writes; then the next command. Half of them on a topic, half on the repo's CLAUDE.local.md
    r = random.Random(f"{SEED} {k}"); C = collections.Counter(); saw = []; topic = ("aa", "repo")[k % 2]; w = World(f"r{k}", random.Random(k)); (w.c / "self-improve/settings.md").write_bytes(b"mode: auto\n"); f = w.c / "rules/aa.md" if topic == "aa" else w.proj / "CLAUDE.local.md"
    if topic == "repo": f.write_bytes(b"# Mine\n\nWords of my own.\n")
    for x in "KM": w.si("b", "note", topic, "--ok", "--asked", facts="".join(f"{x}{i} stands\n" for i in range(8)))
    w.keep("start"); was = look(f); want = {}; assert was.count(b" stands ") == 16 and b"Words of my own." in was, was; old = lambda x: x is not None and b"Words of my own." in x and all(b"- K%d stands" % i in x for i in range(8))
    for n, (a, facts) in SAVES.items(): w.back("start"); w.si("b", *(topic if x == "TOPIC" else x for x in a), facts=facts); want[n] = look(f); assert want[n] != was and old(want[n]), (n, want[n])
    while time.time() < STOP:
        n = r.choice(list(SAVES)); a, facts = SAVES[n]; w.back("start"); how = r.choice(["temp", "file"]); s = r.random() * (.06 if how == "temp" else .004); p = w.start("b", [topic if x == "TOPIC" else x for x in a]); p.stdin.write(facts.encode()); p.stdin.close()
        while p.poll() is None:
            try:
                if any((w.c / "self-improve").glob("write.tmp.*")) if how == "temp" else not f.exists() or f.stat().st_size != len(was): break
            except OSError: break
        gone_seen = not f.exists(); time.sleep(s); p.kill(); p.wait(); p.stdout.close(); p.stderr.close(); time.sleep(.05); w.free(); now = look(f); C[topic, n, "stops"] += 1; C[topic, n, "file missing for a moment, seen from outside"] += gone_seen
        state = "file missing" if now is None else "file empty" if not now.strip(b"\0\r\n ") else "as before" if now == was else "as after" if now == want[n] else "half of the undo, row 118" if n == "undo" and old(now) else "other"; C[topic, n, state] += 1
        if state in ("file missing", "file empty", "other"):
            every = files(w); o = w.si("b", "note", "zz", "--ok", "--asked", facts="Next one\n"); x1 = look(f); o2 = w.si("b", "note", topic, "--ok", "--asked", facts="Into the same\n"); x2 = look(f); C[topic, n, "back after the next commands" if old(x2) else "stays lost"] += 1
            if len(saw) < 3: saw.append((topic, n, how, f"{s:.4f}", state, every, o[-300:], x1 and x1[-200:], o2[-300:], x2 and x2[-300:]))
    return C, saw
MOVE = {"5.1": "[Microsoft.VisualBasic.FileIO.FileSystem]::MoveFile($t,$f,$true)", "7": "[IO.File]::Move($t,$f,$true)"}[PS]
LOOP = "Add-Type -AssemblyName Microsoft.VisualBasic; $f='FILE'; $t='TEMP'; $u=New-Object Text.UTF8Encoding($false); for($i=0;;$i++){ [IO.File]::WriteAllText($t, \"start $i`n\" + ('x' * 700) + \"`nend $i`n\", $u); if (-not [IO.File]::Exists($f)) { [IO.File]::Move($t,$f) } else { HOW } }"
HOWS = {"Replace": "[IO.File]::Replace($t,$f,[NullString]::Value)", "Replace with a backup": "[IO.File]::Replace($t,$f,$f+'.was')", "move": MOVE}
def bare(k):      # nothing but the replacing, all the time, ended at random
    name = list(HOWS)[k]; r = random.Random(f"bare {SEED} {k}"); d = top / f"bare{k}"; C = collections.Counter(); saw = []
    while time.time() < STOP:
        shutil.rmtree(d, True); d.mkdir(); f = d / "aa.md"; f.write_bytes(b"first\n"); p = subprocess.Popen([EXE, "-NoProfile", "-Command", LOOP.replace("HOW", HOWS[name]).replace("FILE", str(f)).replace("TEMP", str(d / "write.tmp"))], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        t = time.time()
        while time.time() - t < 20 and p.poll() is None:
            try:
                if f.read_bytes() != b"first\n": break
            except OSError: pass
        time.sleep(.01 + .3 * r.random()); alive = p.poll() is None; p.kill(); told = p.communicate()[0]; C["ended"] += 1; C["loop had ended by itself"] += not alive; names = sorted(x.name for x in d.iterdir()); time.sleep(.02)
        try: x = f.read_bytes(); m = re.fullmatch(rb"start (\d+)\nx{700}\nend (\d+)\n", x); state = "whole" if m and m[1] == m[2] else "first again" if x == b"first\n" else "file empty" if not x.strip(b"\0") else "other"
        except OSError: state = "file missing"
        C[state] += 1
        if state != "whole" and len(saw) < 4: saw.append((name, state, names, {n: (d / n).read_bytes()[:40] for n in names if (d / n).exists()}, told[-300:]))
    return C, saw, name
STOP = time.time() + 60 * float(os.environ.get("MINUTES", "12"))
try:
    with ThreadPoolExecutor(5) as ex: P = [ex.submit(plugin, k) for k in range(2)]; B = [ex.submit(bare, k) for k in range(3)]; P = [p.result() for p in P]; B = [b.result() for b in B]
    print("plugin", {str(k): v for k, v in sorted(sum((c for c, _ in P), collections.Counter()).items())}); [print("bare", b[2], dict(b[0])) for b in B]
    for _, saw, *_ in [*P, *B]:
        for x in saw: print("SAW", *x, sep="\n   ")
finally: shutil.rmtree(top, True)
