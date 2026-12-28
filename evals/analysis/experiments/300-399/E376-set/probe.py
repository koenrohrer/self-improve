#!/usr/bin/env python3
"""Experiment 376: probe.py <plugin b> <plugin v>, with SEED and SHELL_ONLY=5.1 or 7. The PowerShell part puts a new file in the place of the old one in one step, so a write that is ended leaves the old one or the new one.
b is the plugin without the repair, v has it. No model; made-up homes, repos and notes. It judges its conditions itself and ends with 1 when one does not hold. On Linux only 4 and 6.

1 v: a save, a correction and an undo are ended at a random moment, most of them while they write. Every file that was there before is still there, whole: the notes as before or as after, an undo of many lines also in between (row 118),
  history and log not shorter. The next save into the same file keeps every note and the user's own words, and nothing of the stopped write is left beside it
2 v: nothing but Write-Note as it stands in si.ps1, all the time, on a topic, a repo's file, the history and a repo on another drive, ended at random: each file is whole. While Windows moves a file over
  another, a look can find none for a blink, also with a bare move (look.py); so it may be seen missing in 1 of 20 stops at most, where b shows it in most
3 b: the same looks and stops find a file missing or empty
4 random series of saves, corrections, removals and undos: every reply and every byte in the home and the repo is the same in b and v
5 a file that another program holds open for a moment, or all the time, one that is read-only, one with rights of its own, one behind a link, one beside what an earlier stop left and one on another drive
6 how long a save takes"""
import collections, os, random, re, shutil, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
ARMS = dict(zip("bv", (Path(x).resolve() for x in sys.argv[1:3]))); SEED = int(os.environ.get("SEED", "1")); NT = os.name == "nt"; PS = os.environ["SHELL_ONLY"]; MINUTES = float(os.environ.get("MINUTES", "12")); SERIES = int(os.environ.get("SERIES", "12")); STEPS = 14; PAIRS = int(os.environ.get("PAIRS", "24"))
RUN = [{"5.1": "powershell", "7": "pwsh"}[PS], "-NoProfile", *(["-ExecutionPolicy", "Bypass"] if NT else []), "-File"]; WORKERS = max(2, os.cpu_count() or 2)
top = Path(tempfile.mkdtemp(prefix="one step ")).resolve(); far = None; wrong = []; MARK = "<!-- managed by self-improve -->"
if NT:
    for d in "DEC":
        if not str(top).upper().startswith(d + ":") and os.path.exists(d + ":\\"):
            try: far = Path(tempfile.mkdtemp(prefix="one step ", dir=d + ":\\")); break
            except OSError: pass
def hold(what, good, told=""): print(("ok   " if good else "FAIL ") + f"{what} | {str(told)[:2500]}", flush=True); good or wrong.append(what)

class World:
    def __init__(self, name, proj=None, mode="auto"):
        self.t = top / name; self.now = self.t / "now"; self.h = self.now / "home"; self.c = self.h / ".claude"; self.s = self.c / "self-improve"; self.proj = proj or self.now / "proj"
        (self.c / "rules").mkdir(parents=True); self.s.mkdir(); self.proj.mkdir(parents=True, exist_ok=True); subprocess.run(["git", "init", "-q", str(self.proj)], check=True, capture_output=True); (self.s / "settings.md").write_bytes(f"mode: {mode}\n".encode())
        self.aa = self.c / "rules/aa.md"; self.repo = self.proj / "CLAUDE.local.md"
    def env(self, arm): return {**{k: v for k, v in os.environ.items() if not k.startswith("CLAUDE") and k != "HOME"}, "HOME": self.h.as_posix(), "USERPROFILE": str(self.h), "CLAUDE_PLUGIN_ROOT": ARMS[arm].as_posix(), "SELF_IMPROVE_TODAY": "2026-12-08"}
    def start(self, arm, a): return subprocess.Popen([*RUN, str(ARMS[arm] / "hooks/win/si.ps1"), *a], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=self.env(arm), cwd=self.proj)
    def si(self, arm, *a, facts=""): o, e = self.start(arm, a).communicate(facts.encode()); return (o + (b"\nSTDERR " + e if e else b"")).decode("utf-8", "replace").replace("\r\n", "\n")
    def free(self): (self.s / "note.lock").unlink(missing_ok=True)      # what a stopped command left; the plugin takes it over after a minute
    def all(self): return {f.relative_to(self.now).as_posix(): f.read_bytes() for f in sorted(self.now.rglob("*")) if f.is_file() and not re.search(r"(^|/)(\.git|\.cache|AppData|\.local)/", f.relative_to(self.now).as_posix())}
    def keep(self, name): shutil.rmtree(self.t / name, True); shutil.copytree(self.now, self.t / name, symlinks=True)
    def back(self, name):
        for i in range(40):
            try: shutil.rmtree(self.now); break
            except FileNotFoundError:
                if not self.now.exists(): break
            except OSError:
                if i == 39: raise
            time.sleep(.1)
        shutil.copytree(self.t / name, self.now, symlinks=True)

SAVES = {"save": (("note", "TOPIC", "--ok", "--asked"), "N1 is new\n"), "correction": (("note", "TOPIC", "--ok", "--asked", "--replace", "K1 stands"), "K1 stands corrected\n"), "undo": (("undo",), "")}
def stops(k):      # 1 and 3
    r = random.Random(f"stops {SEED} {k}"); C = collections.Counter(); bad = []; topic = ("aa", "repo")[k % 2]; w = World(f"stop{k}"); f = w.aa if topic == "aa" else w.repo
    f.write_bytes((f"{MARK}\n# Aa: mine\n\n" if topic == "aa" else "# Mine\n\n").encode() + b"Words of my own.\n")
    for x in "KM": w.si("b", "note", topic, "--ok", "--asked", facts="".join(f"{x}{i} stands\n" for i in range(8)))
    w.keep("start"); start = w.all(); was = f.read_bytes(); want = {}; old = lambda x: b"Words of my own." in x and all(b"- K%d stands" % i in x for i in range(8)); assert old(was) and was.count(b" stands ") == 16, was; long = [n for n in start if n.endswith(("history.md", "log.md"))]; assert len(long) == 2
    for n, (a, facts) in SAVES.items(): w.back("start"); w.si("b", *(topic if x == "TOPIC" else x for x in a), facts=facts); want[n] = f.read_bytes(); assert want[n] != was and old(want[n])
    while time.time() < STOP:
        n = r.choice(list(SAVES)); arm = r.choice("bv"); a, facts = SAVES[n]; how = r.choice(["temp", "file", "file"]); s = r.random() * (.06 if how == "temp" else .003) * r.choice([0, 1]); w.back("start"); p = w.start(arm, [topic if x == "TOPIC" else x for x in a]); p.stdin.write(facts.encode()); p.stdin.close(); fresh = lambda: any(w.s.glob("write.tmp.*")) or f.with_name(f.name + ".self-improve.tmp").exists()
        while p.poll() is None:
            try:
                if fresh() if how == "temp" else not f.exists() or f.stat().st_size != len(was): break
            except OSError: break
        time.sleep(s); p.kill(); p.wait(); p.stdout.close(); p.stderr.close(); time.sleep(.03); w.free(); now = w.all(); g = f.relative_to(w.now).as_posix(); C[arm, "stops"] += 1
        x = now.get(g); gone = [y for y in start if not now.get(y)]; state = "a file lost" if gone else "before" if x == was else "after" if x == want[n] else "between, an undo" if n == "undo" and old(x) else "torn"
        if state != "a file lost" and any(not now[y].startswith(start[y]) for y in long): state = "history or log shorter"
        C[arm, state] += 1
        if arm == "b": continue
        o = w.si("v", "note", topic, "--ok", "--asked", facts="Next one\n"); y = f.read_bytes() if f.exists() else b""; left = [z for z in w.all() if re.search(r"\.md(\..*tmp|~RF.*)$", z)]
        if state not in ("before", "after", "between, an undo") or "Saved: Next one" not in o or not old(y) or b"- Next one" not in y or left: bad.append(("1", topic, n, how, f"{s:.4f}", state, gone, o[-300:], left, y[-200:]))
    return C, bad

LOOP = r'''
$targets = @(TARGETS); for ($i = 0; ; $i++) { foreach ($f in $targets) { Write-Note $f @("start $i", ('x' * 700), "end $i") } }
'''
def loops(k):      # 2 and 3: arm by arm, the function itself
    arm = "bv"[k]; r = random.Random(f"loops {SEED} {arm}"); w = World(f"loop{arm}", far / f"loop {arm}" if far else None); d = top / f"plugin {arm}"; shutil.copytree(ARMS[arm], d); C = collections.Counter(); bad = []
    near = w.t / "near"; near.mkdir(); (near / "CLAUDE.local.md").write_bytes(b""); T = {"topic": w.aa, "repo": near / "CLAUDE.local.md", "history": w.s / "history.md", **({"other drive": w.repo} if far else {})}
    s = (d / "hooks/win/si.ps1").read_text(encoding="utf-8").split("\ntry {\n  if ($cmd"); assert len(s) == 2; run = d / "hooks/win/loop.ps1"; run.write_text(s[0] + LOOP.replace("TARGETS", ", ".join("'" + f.as_posix() + "'" for f in T.values())), encoding="utf-8")
    while time.time() < STOP:
        for f in T.values(): f.parent.mkdir(exist_ok=True); [x.unlink() for x in f.parent.glob(f.name + "*")]; f.write_bytes(b"first\n")
        p = subprocess.Popen([*RUN, str(run)], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=w.env(arm), cwd=w.now); t = time.time(); last = list(T.values())[-1]
        while time.time() - t < 30 and p.poll() is None:      # looked at rarely, and never opened: that would be in its way
            try:
                if last.stat().st_size != 6: break
            except OSError: break
            time.sleep(.01)
        aim = r.choice([*T.values(), None]); t = time.time(); time.sleep(.3 * r.random())
        while aim and time.time() - t < 2:      # most of them at the first moment in which one of the files is seen missing, if there is one
            if not aim.exists(): C[arm, "seen missing"] += 1; break
        alive = p.poll() is None; p.kill(); told = p.communicate()[0]; time.sleep(.02); C[arm, "stops"] += 1
        if not alive: bad.append(("2 ended by itself", arm, told[-600:])); continue
        for n, f in T.items():
            x = f.read_bytes() if f.exists() else None; m = x and re.fullmatch(rb"start (\d+)\nx{700}\nend (\d+)\n", x); state = "missing" if x is None else "empty" if not x.strip(b"\0") else "whole" if m and m[1] == m[2] or x == b"first\n" else "torn"; C[arm, n, state] += 1; C[arm, "lost"] += state != "whole"
            if arm == "v" and state != "whole": bad.append(("2", n, state, [y.name for y in f.parent.iterdir()]))
    return C, bad

def series(seed):
    r = random.Random(f"series {seed}"); w = World(f"s{seed}", mode=r.choice(["auto", "auto", "ask"])); C = collections.Counter(); bad = []; e = r.choice(["\n", "\n", "\r\n"])
    w.aa.write_bytes((b"\xef\xbb\xbf" if r.random() < .4 else b"") + f"{MARK}{e}# Aa: mine{e}{e}Words of my own.{e}- H0 by hand (2026-10, told by user){e}- H1 by hand (2026-10, told by user){r.choice(['', e])}".encode())
    if r.random() < .5: w.repo.write_bytes(b"# Mine\n\nWords.\n")
    for step in range(STEPS):
        have = [l[2:].split(" (20")[0] for f in [*(w.c / "rules").glob("*.md"), w.repo] if f.exists() for l in f.read_text(encoding="utf-8").split("\n") if l.startswith("- ")]; k = r.random(); where = r.choice(["aa", "aa", "bb", "repo"]); facts = ""
        if k < .4 or not have: a = ("note", where, "--ok", "--asked"); facts = "".join(f"F{step}x{i} is a fact 🙂 `x` $HOME \\b\n" for i in range(r.choice([1, 2, 7])))
        elif k < .55: a = ("note", where, "--ok", "--replace", r.choice(have)); facts = f"F{step} is the new wording\n"
        elif k < .7: a = ("note", where, "--ok", "--remove", r.choice(have))
        else: a = ("undo", *([str(r.randint(1, 5))] if r.random() < .5 else []))
        w.keep("start"); got = {}
        for arm in "bv":
            if arm == "v": w.back("start")
            got[arm] = w.si(arm, *a, facts=facts), w.all()
        (bo, bf), (vo, vf) = got["b"], got["v"]; C["steps"] += 1; C["steps that wrote"] += vf != {f.relative_to(w.t / "start").as_posix(): f.read_bytes() for f in (w.t / "start").rglob("*") if f.is_file() and ".git/" not in f.as_posix()}
        if bo != vo or "STDERR" in vo or bf != vf: bad.append(("4", seed, a, bo[-400:], vo[-400:], [(k, bf.get(k), vf.get(k)) for k in {**bf, **vf} if bf.get(k) != vf.get(k)][:2]))
    return C, bad

class Open:      # another program has the file open, and lets others do SHARE with it: 1 read, 2 write, 4 replace
    def __init__(self, f, share):
        import ctypes
        from ctypes import wintypes
        self.k = k = ctypes.WinDLL("kernel32", use_last_error=True); k.CreateFileW.restype = wintypes.HANDLE; k.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]; k.CloseHandle.argtypes = [wintypes.HANDLE]
        self.h = k.CreateFileW(str(f), 0x80000000, share, None, 3, 0, None); assert self.h not in (None, wintypes.HANDLE(-1).value), ctypes.get_last_error()
    def close(self): self.k.CloseHandle(self.h)
def rights(f): return sorted(x.strip() for x in subprocess.run(["icacls", str(f)], capture_output=True, encoding="utf-8", errors="replace").stdout.replace(str(f), "").splitlines() if ":" in x)
def cases():
    T = {}; OWN = b"# Mine\n\nWords of my own.\n- K0 stands (2026-12, told by user)\n"
    def one(name, arm, f, w, topic, before=lambda: None, after=lambda: None, look=lambda: None):
        own = (f"{MARK}\n" if topic == "aa" else "").encode() + OWN; f.parent.mkdir(exist_ok=True); f.write_bytes(own); before(); t = time.time(); o = w.si(arm, "note", topic, "--ok", "--asked", facts="N1 is new\n"); took = time.time() - t; seen = look(); after()
        x = f.read_bytes() if f.exists() else b"(missing)"; T.setdefault(name, {})[arm] = {"saved": o.startswith("Saved: N1"), "file": "new" if x == own + b"- N1 is new (2026-12, told by user)\n" else "old" if x == own else x, "left": [y.name for y in f.parent.iterdir() if re.search(r"\.tmp|~RF", y.name, re.I) and "RF1a2b" not in y.name] + [y.name for y in w.s.glob("write.tmp*")], "seen": seen, "s": round(took, 1), "reply": o[:220]}
    for arm in "bv":
        for share, word in ((0, "nothing"), (1, "reading"), (3, "reading and writing"), (7, "everything")):
            for long in (0, 1):
                w = World(f"open{arm}{share}{long}"); h = []; go = ThreadPoolExecutor(1)
                def before(): h.append(Open(w.repo, share)); h.append(go.submit(lambda: (time.sleep(1.5), h[0].close())) if not long else None)
                one(f"open, others may do {word}, {'all the time' if long else 'for a moment'}", arm, w.repo, w, "repo", before, lambda: h[0].close() if long else h[1].result())
        w = World(f"ro{arm}"); one("read-only", arm, w.repo, w, "repo", lambda: os.chmod(w.repo, 0o444), look=lambda: not os.access(w.repo, os.W_OK)); os.chmod(w.repo, 0o666)
        for name, args in (("rights: as the folder gives them", None), ("rights: one more for this file", ["/grant", "*S-1-1-0:(R)"]), ("rights: for this user alone", ["/inheritance:r", "/grant:r", f"{os.environ['USERNAME']}:(F)"])):
            for topic in ("aa", "repo"):
                w = World(f"acl{arm}{len(name)}{topic}"); f = w.aa if topic == "aa" else w.repo; was = []
                one(f"{name}, {topic}", arm, f, w, topic, lambda: (args and subprocess.run(["icacls", str(f), *args], check=True, capture_output=True), was.extend(rights(f))), look=lambda: ("the same", len(was)) if rights(f) == was else (was, rights(f)))
        w = World(f"link{arm}"); aim = w.now / "dots/mine.md"; aim.parent.mkdir(); aim.write_bytes(OWN); w.repo.symlink_to(aim); one("behind a link", arm, aim, w, "repo", look=lambda: w.repo.is_symlink())
        w = World(f"dir{arm}"); aim = w.now / "dots"; aim.mkdir(); shutil.rmtree(w.c / "rules"); (w.c / "rules").symlink_to(aim, True); one("in a folder behind a link", arm, aim / "aa.md", w, "aa", look=lambda: (w.c / "rules").is_symlink())
        w = World(f"hid{arm}"); one("hidden", arm, w.repo, w, "repo", lambda: subprocess.run(["attrib", "+H", str(w.repo)], check=True), look=lambda: "H" in subprocess.run(["attrib", str(w.repo)], capture_output=True, encoding="utf-8", errors="replace").stdout[:12])
        w = World(f"tmp{arm}"); x = w.repo.with_name("CLAUDE.local.md~RF1a2b.TMP"); x.write_bytes(b"from an earlier stop\n"); one("beside what an earlier stop left", arm, w.repo, w, "repo", look=lambda: x.read_bytes()); x.unlink()
        if far: w = World(f"far{arm}", far / f"proj {arm}"); one("on another drive", arm, w.repo, w, "repo")
    bad = []
    for name, x in T.items():
        b, v = x["b"], x["v"]; print("     ", name, "| b", {k: y for k, y in b.items() if k != "reply" or not b["saved"]}, "| v", {k: y for k, y in v.items() if k != "reply" or not v["saved"]}, flush=True)
        if v["file"] != ("new" if v["saved"] else "old") or v["left"] or name != "hidden" and v["seen"] != (("the same", v["seen"][1]) if "rights" in name else b["seen"]) or v["saved"] != b["saved"] or "STDERR" in v["reply"]: bad.append(("5", name, b, v))
    return bad

def pace(kind):
    w = World(f"pace {kind}"); w.si("b", "note", "aa", "--ok", "--asked", facts="kept\n"); w.keep("start"); T = {"b": [], "v": []}
    for i in range(PAIRS):
        for arm in ("bv", "vb")[i % 2]: w.back("start"); t = time.perf_counter(); o = w.si(arm, "note", "aa", "--ok", "--asked", facts="one more\n"); T[arm].append(time.perf_counter() - t); assert o.startswith("Saved: "), o
    m = statistics.median(v / b for v, b in zip(T["v"], T["b"])); return m, f"{m:.3f}, b {statistics.median(T['b']) * 1000:.0f} ms, v {statistics.median(T['v']) * 1000:.0f} ms, {PAIRS} pairs"

try:
    p = pace("save"); STOP = 0
    with ThreadPoolExecutor(WORKERS) as ex:
        S = list(ex.map(series, range(SEED * 100, SEED * 100 + SERIES))); C = sum((c for c, _ in S), collections.Counter()); bad = [x for _, b in S for x in b]; hold("4 random series: b and v say and write the same", not bad and C["steps that wrote"] >= 30, f"{len(bad)} wrong of {C['steps']}, {C['steps that wrote']} wrote {bad[:2]}")
        if NT:
            x = cases(); hold("5 held open, read-only, rights, links, another drive" + ("" if far else ": NO OTHER DRIVE"), not x and far, f"{len(x)} wrong {x[:3]}")
            STOP = time.time() + 60 * MINUTES; L = [ex.submit(loops, k) for k in range(2)]; K = list(ex.map(stops, range(max(2, WORKERS - 2)))); L = [x.result() for x in L]
            C = sum((c for c, _ in K), collections.Counter()); D = sum((c for c, _ in L), collections.Counter()); bad = [x for _, b in K for x in b]; more = [x for _, b in L for x in b]
            print("      stops of a command", {str(k): v for k, v in sorted(C.items(), key=str)}); print("      stops of Write-Note alone", {str(k): v for k, v in sorted(D.items(), key=str)})
            hold("1 v: no file lost or torn by a stop, and the next save keeps all", not bad and C["v", "stops"] >= 100, f"{len(bad)} wrong of {C['v', 'stops']} {bad[:3]}")
            hold("2 v: Write-Note alone, all the time: the file hardly ever out of sight, and whole when it is ended", not more and D["v", "seen missing"] * 20 <= D["v", "stops"] and D["v", "stops"] >= 50, f"{len(more)} wrong in {D['v', 'stops']}, seen missing {D['v', 'seen missing']} times {more[:3]}")
            n = C["b", "a file lost"] + C["b", "torn"]; hold("3 b: the same looks and stops find the fault", n + D["b", "lost"] >= 3 and D["b", "seen missing"] >= 50, f"lost by a stop: {n} of {C['b', 'stops']}, and alone {D['b', 'lost']} files in {D['b', 'stops']}; seen missing {D['b', 'seen missing']} times")
    hold("6 how long a save takes", p[0] <= 1.15, p[1])
finally: shutil.rmtree(top, True); far and shutil.rmtree(far, True)
sys.exit(bool(wrong))
