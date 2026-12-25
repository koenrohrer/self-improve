#!/usr/bin/env python3
"""Tests for hooks/lib/track.sh, the track record of each note. Run: python3 dev/test_track.py [--seeds N] [--first SEED] [--powershell 5.1|7]
With --powershell, on Windows only, the same for hooks/win/track.ps1, which counts where there is no Git Bash; no topic moves out of the session there.

The core is a replay: 200 random events (requests, saves, corrections, removals, undos, re-checks, files renamed by hand, topics that move
out of the session and back, new sessions) are sent to the real script and, beside it, to a small model in Python that knows only what the
events mean. Every 20 events and at the end the counts the script shows for every note have to be the model's."""
import atexit, json, os, random, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
NT = os.name == "nt"; BASH = os.environ.get("TEST_BASH", r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash")
PLUGIN = Path(__file__).resolve().parent.parent / "plugin"; TOP = tempfile.mkdtemp(prefix="trk-"); atexit.register(shutil.rmtree, TOP, True); results = []
def ok(name, cond, detail=""): results.append((name, bool(cond), str(detail)))

class Box:
    """A throwaway home folder and repo."""
    def __init__(self, plugin=PLUGIN):
        self.root = Path(tempfile.mkdtemp(dir=TOP)).resolve(); self.c = self.root / "home/.claude"; self.proj = self.root / "proj"; self.plugin = plugin
        self.day = "2026-12-01"; self.proj.mkdir(parents=True); self.put(self.c / "self-improve/settings.md", "mode: auto\n")
    def put(self, p, text): p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(text.encode()); return p
    def read(self, rel): p = self.c / rel; return p.read_bytes().decode() if p.exists() else ""
    def run(self, *args, **k):
        out = self.call(*args, **k)
        if args[0] in ("note", "undo"): self.turn_ends()          # the turn in which something was saved ends, as every turn does
        return out
    def turn_ends(self): return self.call("page-refresh", stdin=json.dumps({"session_id": "s1", "cwd": self.proj.as_posix()}))
    def call(self, *args, stdin="", env=None):
        e = {"HOME": str(self.root / "home"), "USERPROFILE": str(self.root / "home"), "SELF_IMPROVE_TODAY": self.day, "CLAUDE_PLUGIN_ROOT": self.plugin.as_posix(), "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1",
             "SELF_IMPROVE_STEER": "full", "PATH": os.environ["PATH"], **({"LANG": "en_US.UTF-8"} if sys.platform == "darwin" else {}), **{x: os.environ[x] for x in ("TEMP", "TMP", "SYSTEMROOT") if x in os.environ}, **(env or {})}
        p = subprocess.run([BASH, (self.plugin / "hooks/si.sh").as_posix(), *args], input=stdin.encode(), capture_output=True, env=e, cwd=self.proj)
        if p.stderr: ok("nothing on stderr: " + " ".join(args)[:60], False, p.stderr.decode("utf-8", "replace"))
        return p.stdout.decode("utf-8", "replace").replace("\r\n", "\n")
    def ask(self, prompt, sid="s1", cwd=None): return self.run("prompt", stdin=json.dumps({"session_id": sid, "cwd": cwd or self.proj.as_posix(), "prompt": prompt}))
    def start(self, sid="s1"): return self.run("session-start", stdin=json.dumps({"session_id": sid, "cwd": self.proj.as_posix(), "source": "startup"}))
    def save(self, topic, text, *more): return self.run("note", topic, *more, stdin=text + "\n")
    def shown(self, *a):
        """{the note's words: (came up, corrected, re-checked)} as the script prints them"""
        got = {}
        for l in self.run("track", *a).split("\n"):
            if m := re.match(r"- (.*) \(20\d\d-\d\d, (?:told|found).*\) \[([^\[]*)\]$", l):
                n = lambda w: int((re.search(w + r" (\d+) time", m[2]) or [0, 0])[1])
                got[m[1]] = (n("came up"), n("corrected"), n("re-checked"))
        return got

class PsBox(Box):
    """The same, with the PowerShell script in place of the bash one."""
    shell = ""
    def call(self, *args, stdin="", env=None):
        import test_windows as tw
        e = tw.env_for(self.root / "home", self.plugin, SELF_IMPROVE_TODAY=self.day, **(env or {})); si = self.plugin / "hooks/win/si.ps1"
        if args[0] in ("prompt", "page-refresh", "session-start"): rc, out, err = tw.hook(self.shell, f'& "{si}" {args[0]}', stdin, e, self.proj)
        else: rc, out, err = tw.si(self.shell, self.plugin, e, self.proj, *args, facts=stdin.rstrip("\n") if stdin else None)
        if err or rc: ok("no error: " + " ".join(args)[:60], False, (rc, err))
        return out

# ---- 200 events, replayed
TOPICS = ["portkey", "warehouse", "releases", "grafana", "onboarding", "invoices", "terraform", "working-style"]
WORDS = [a + b for a in ("bal", "cor", "dun", "fex", "gim", "hob", "jat", "kel", "lum", "nor", "pil", "rav", "sot", "tun", "vek", "wib") for b in ("ando", "erik", "ossa", "umin", "yple", "arto", "izen", "ulfo")]
def replay(seed, events=200):
    rnd = random.Random(seed); ps = bool(PsBox.shell); b = PsBox() if ps else Box(); words = iter(rnd.sample(WORDS * 9, len(WORDS) * 9)); b.start()
    files = {}            # topic -> its notes, in order
    rec = {}              # a note's words -> [came up, corrected, re-checked]
    past = []             # changes that still stand or are undos: [id, kind, topic, old, new, sign]
    checks = {}; ids = 0; done = {}
    def short(n): return re.match(r".* rule \d+", n)[0]
    def fresh(): return "The " + " ".join(next(words) for _ in range(4)) + f" rule {rnd.randrange(10**6)}" + rnd.choice(["", "", " für Köln", " – 5 €"])
    def carry(a, b, d):   # a was corrected to b (1), or that was taken back (-1): the record goes along. Where the same sentence still stands in another topic, it keeps its own
        x = [max(i, j) for i, j in zip(rec.get(a, [0, 0, 0]), rec.get(b, [0, 0, 0]))]; x[1] = max(x[1] + d, 0); rec[b] = x
        if not any(a in files[t] for t in files): rec.pop(a, None)
    def cold(t): return (b.c / f"self-improve/notes/{t}.md").exists()
    def all_notes(): return [(t, n) for t in files for n in files[t]]
    def same(where):
        want = {n: tuple(rec.get(n, (0, 0, 0))) for _, n in all_notes()}; got = b.shown()
        if got != want: checks.setdefault("bad", f"seed {seed}, event {where}: " + str({k: (want.get(k), got.get(k)) for k in {**want, **got} if want.get(k) != got.get(k)})[:900])
    for e in range(events):
        kind = rnd.choices(["ask", "add", "replace", "remove", "undo", "check", "rename", "budget", "start", "day", "move", "other"], [34, 14, 9, 5, 9, 7, 3, 4, 4, 4, 3, 4])[0]
        notes = all_notes()
        if e < 4 or (not notes and kind not in ("start", "day", "budget")): kind = "add"
        kind = {4: "ask", 5: "replace", 6: "check", 7: "undo", 8: "budget"}.get(e, kind)          # so that every seed tries each of them
        if ps and kind == "budget": kind = "start"          # no topic moves out of the session there
        done[kind] = done.get(kind, 0) + 1
        if kind == "ask":                     # names one or two topics, or one that has no notes
            named = rnd.sample(sorted(set(TOPICS) - {"working-style"}), rnd.choice([1, 1, 2]))
            b.ask(rnd.choice(["look at {} please", "why does {} fail on the second run", "add a flag for {}"]).format(" and ".join(named))); b.run("page-refresh", stdin=json.dumps({"session_id": "s1", "cwd": b.proj.as_posix()}))
            for n in {n for t in named for n in files.get(t, [])}: rec.setdefault(n, [0, 0, 0])[0] += 1      # one request counts once, also for a sentence that stands in both topics
        elif kind == "other":                 # no topic; or a request to the plugin itself, or a paused session: not counted
            t = rnd.choice(notes)[0]
            w = rnd.randrange(3)
            if w == 0: b.ask("write a haiku on the sea")
            if w == 1: b.ask(f"/self-improve:notes-show {t}")
            if w == 2: b.run("pause", "quiet"); b.ask(f"look at {t}", sid="quiet")
        elif kind == "add":
            t = rnd.choice(TOPICS); n = fresh(); out = b.save(t, n, *(["--found", "grep x y"] if rnd.random() < .4 else [])); ids += 1
            if "Saved: " not in out: checks.setdefault("bad", f"seed {seed}: add said {out}")
            files.setdefault(t, []).append(n); past.append([ids, "add", t, None, n, 0])
        elif kind == "replace":
            t, n = rnd.choice(notes); m = fresh(); out = b.save(t, m, "--replace", short(n)); ids += 1
            if "(replaced: " not in out: checks.setdefault("bad", f"seed {seed}: replace said {out}")
            files[t][files[t].index(n)] = m; carry(n, m, 1); past.append([ids, "replace", t, n, m, 1])
        elif kind == "remove":
            t, n = rnd.choice(notes); b.run("note", t, "--remove", short(n)); ids += 1; files[t].remove(n); past.append([ids, "remove", t, n, None, 0])
        elif kind == "move":                  # to another topic, as the notes check does it: removed here, saved there
            t, n = rnd.choice(notes); u = rnd.choice([x for x in TOPICS if n not in files.get(x, [])] or [None])
            if not u: continue          # a sentence stands in a topic once: the note command would write nothing
            b.run("note", t, "--remove", short(n)); out = b.save(u, n); ids += 2
            if "Saved: " not in out: checks.setdefault("bad", f"seed {seed}: move said {out}")
            files[t].remove(n); files.setdefault(u, []).append(n)
            past += [[ids - 1, "remove", t, n, None, 0], [ids, "add", u, None, n, 0]]
        elif kind == "undo":
            some = [c for c in past[-6:] if c[3] is None or c[3] not in files.get(c[2], [])]
            if not some: continue
            c = rnd.choice(some); out = b.run("undo", str(c[0]))
            if "Undone: " not in out: done["undo refused"] = done.get("undo refused", 0) + 1; continue
            ids += 1; past.remove(c); _, k, t, old, new, sign = c
            if k == "add": files[t].remove(new); past.append([ids, "remove", t, new, None, 0])
            if k == "remove": files.setdefault(t, []).append(old); past.append([ids, "add", t, None, old, 0])
            if k == "replace": files[t][files[t].index(new)] = old; carry(new, old, -sign); past.append([ids, "replace", t, new, old, -sign])
        elif kind == "check":
            some = rnd.sample(notes, min(len(notes), rnd.choice([1, 2, 3]))); out = b.run("checked", stdin="".join(f"- {n} (2026-01, told by user)\n" for _, n in some))
            for n in {n for _, n in some}: rec.setdefault(n, [0, 0, 0])[2] += 1
        elif kind == "rename":                # by hand; what the history says of the old name can no longer be undone, so it is left alone
            t = rnd.choice(notes)[0]; u = next((x for x in TOPICS if not files.get(x) and x != "working-style"), None)
            if not u or t == "working-style" or cold(u) or (b.c / f"rules/{u}.md").exists(): continue
            d = b.c / ("self-improve/notes" if cold(t) else "rules"); (d / f"{t}.md").rename(d / f"{u}.md"); files[u] = files.pop(t); past = [c for c in past if c[2] not in (t, u)]; b.start()
        elif kind == "budget": b.put(b.c / "self-improve/settings.md", f"mode: auto\nloaded_notes: {[200, 0, 1500, 600][done[kind] % 4 - 1]}\n"); b.start(); done["cold"] = max(done.get("cold", 0), sum(map(cold, TOPICS)))
        elif kind == "start": b.start(f"s{e}")
        elif kind == "day": b.day = f"{2026 + (int(b.day[5:7]) == 12)}-{int(b.day[5:7]) % 12 + 1:02d}-{rnd.randrange(1, 28):02d}"; b.start()
        if e % 20 == 19: same(e)
    same("end"); got = b.shown()
    return checks.get("bad", ""), done, got

# ---- what counts, one case at a time
MARK = "<!-- managed by self-improve -->\n"
def by_hand(b):
    """A value that somebody takes out of a note by hand is out of the record when that turn ends, also when no note came up in it."""
    left = []; si = b.c / "self-improve"; cold = [] if PsBox.shell else [("waits", "file")]      # no topic waits outside the session there
    for topic, how in [("vault", "line"), ("working-style", "line"), ("ledger", "file"), ("about-me", "file"), ("conventions", "older copy"), ("keys", "older copy"), ("busy", "line, while another session writes"), *cold]:
        word = "hunter" + "7Tq4mXw2RkP9" + topic[:2]; line = f"- The {topic} password is {word} (2026-12, told by user)\n"; p = b.put(si / "notes/waits.md" if topic == "waits" else b.c / f"rules/{topic}.md", MARK + f"# {topic}\n{line}- A second note on {topic} (2026-12, told by user)\n")
        b.run("checked", stdin=line); b.turn_ends(); had = word in b.read("self-improve/track.tsv"); clean = p.read_bytes().replace(line.encode(), b"")
        for f in b.c.rglob("*"): then = time.time() - (100 if f.name.startswith("track.") else 200); os.utime(f, (then, then))      # the last turn is a while ago: times that are nearly the same count as changed in bash 3.2
        if how.startswith("line"): p.write_bytes(clean)
        elif how == "file": p.unlink()
        else: old = p.with_name("older"); old.write_bytes(clean); os.utime(old, (1.7e9, 1.7e9)); os.replace(old, p)
        if "," in how: (si / "note.lock").touch(); b.turn_ends(); (si / "note.lock").unlink()
        b.turn_ends(); kept = [f.name for f in si.glob("track.*") if word.lower() in f.read_text(encoding="utf-8", errors="replace").lower()]
        if not had or kept: left.append(f"{topic}, the {how}: {'still in ' + ', '.join(kept) if had else 'was never there'}")
    ok("a value taken out of a note by hand is out of the record at the end of that turn, with no request about a note in it", not left, left)
    b.turn_ends(); was = (si / "track.tsv").stat().st_mtime_ns; b.turn_ends(); ok("the end of a turn in which nothing changed leaves the record alone", (si / "track.tsv").stat().st_mtime_ns == was)
def cases():
    b = Box(); b.start(); K, L = "Every virtual key needs a budget", "The nightly ledger lands in the bucket finance-raw"
    b.save("gateway", K); b.save("exports", L, "--found", "ls x"); one = lambda t: b.shown().get(t, (0, 0, 0))
    b.ask("what is the budget here"); ok("one telling word of a topic is not a request about it", one(K)[0] == 0, b.read("self-improve/track.new"))
    b.ask("give the new virtual key a budget"); ok("two telling words are", one(K)[0] == 1, b.read("self-improve/track.keys"))
    b.ask("GATEWAYS: which ones are down"); ok("so is the topic's name, in capitals and in the plural", one(K)[0] == 2)
    before = b.read("rules/gateway.md"); out = b.run("track", "gateway")
    ok("track shows one topic, its notes as they stand, and changes nothing", before.split("\n")[2] + " [came up 2 times, last 2026-12-01]" in out and L not in out and b.read("rules/gateway.md") == before, out)
    b.run("repo-off"); b.ask("gateway again"); b.run("repo-on"); ok("nothing is counted where saving is off", one(K)[0] == 2)
    b.run("page-refresh", stdin=json.dumps({"session_id": "s1", "cwd": b.proj.as_posix()}))
    ok("the end of a turn moves the counts into the record", "2\t2026-12-01\t0\t0\t\t" + K in b.read("self-improve/track.tsv") and not b.read("self-improve/track.new"), b.read("self-improve/track.tsv"))
    # re-checked
    b.day = "2027-02-03"; out = b.run("checked", stdin=f"- {L} (2026-12, found by Claude, check: `ls x`)\n{K}\n- {K} (2026-12, told by user)\nno such note\n")
    ok("checked: counted, the month of the found note is new, that of the told one stays", one(K)[2] == one(L)[2] == 1 and L + " (2027-02, found by Claude, check: `ls x`)" in b.read("rules/exports.md") and K + " (2026-12, told by user)" in b.read("rules/gateway.md"), b.read("rules/exports.md"))
    ok("checked: says how many, a note given twice once, and names a line that is no note", "Noted as re-checked: 2 of 3." in out and "words: " + K not in out and "Not in the notes in these words: no such note" in out, out)
    win = "\ufeff" + MARK.replace("\n", "\r\n") + "# Win\r\n- Paths take a slash (%s, found by Claude, check: `x`)\r\n- A caf\u00e9 note (2026-01, told by user)"
    p = b.put(b.c / "rules/win.md", win % "2026-01"); b.run("checked", stdin="Paths take a slash\nA caf\u00e9 note\n")
    ok("checked: a file with Windows line ends and a byte-order mark keeps its form", p.read_bytes().decode() == win % "2027-02" and one("A caf\u00e9 note")[2] == 1, p.read_bytes())
    # one repo's own notes count there only
    F = "The fixture loader wants port 7001"; b.put(b.proj / "CLAUDE.local.md", f"- {F} (2026-12, told by user)\n"); b.start(); other = b.root / "other"; other.mkdir()
    b.ask("the fixture loader hangs", cwd=other.as_posix()); a = one(F)[0]; b.ask("the fixture loader hangs"); ok("a repo's own notes come up in that repo only", (a, one(F)[0]) == (0, 1), (a, one(F)))
    if not NT: (b.root / "link").symlink_to(b.proj); b.put(b.c / "self-improve/repos.list", f"{b.root}/link\n{b.proj}\n"); ok("a repo that is also reached through a link is listed once", b.run("track").count(F) == 1, b.run("track"))
    # a secret that somebody wrote into a note by hand is not kept here once the note is gone
    word = "hunter" + "2Zq9xKp42LmW8"; b.put(b.c / "rules/vault.md", MARK + f"# Vault\n- The admin password is {word} (2026-12, told by user)\n- The vault is read by the platform team (2026-12, told by user)\n")
    b.start(); b.ask("who reads the vault"); b.turn_ends(); was = word in b.read("self-improve/track.tsv"); b.run("note", "vault", "--remove", "admin password", "--ok")
    ok("a removed line that held a secret leaves no trace in the record", was and not [p for p in (b.c / "self-improve").glob("track*") if word in p.read_text(errors="replace")], b.read("self-improve/track.tsv"))
    h = Box(); h.start(); by_hand(h)
    # what others would wait for is done at the end of the turn
    b.put(b.c / "rules/hand.md", MARK + "# Hand\n- Hand made notes go too (2026-12, told by user)\n- The hand book is blue (2026-12, told by user)\n"); b.start(); b.ask("look at the hand notes"); b.turn_ends(); T, KEYS = (b.c / "self-improve" / x for x in ("track.tsv", "track.keys"))
    for p in (T, KEYS): os.utime(p, (1.7e9, 1.7e9))
    b.call("note", "gateway", stdin="A new key is announced on Monday\n"); ok("a save neither counts nor reads the telling words again when nothing came up", T.stat().st_mtime == KEYS.stat().st_mtime == 1.7e9)
    b.put(b.c / "rules/hand.md", MARK + "# Hand\n- The hand book is blue (2026-12, told by user)\n"); was = "Hand made" in T.read_text(encoding="utf-8"); b.start(); same = T.stat().st_mtime == 1.7e9; b.turn_ends()
    ok("a line removed by hand leaves the record at the end of the next session's first turn, not at its start", was and same and "Hand made" not in T.read_text(encoding="utf-8") and "The hand book" in T.read_text(encoding="utf-8"), T.read_text(encoding="utf-8"))
    # no text in the session, and a long request in time
    b.put(b.c / "self-improve/notes/ledger.md", MARK + "# L\n- Every ledger row has a tenant (2026-12, told by user)\n"); b.start(); asks = ["add a flag to the export", "look at the gateway", "fix the ledger", "fyi the budget is monthly"]
    was = {p: p.read_bytes() for p in b.c.rglob("*") if p.is_file()}; said = [b.ask(x) for x in asks]; got = b.read("self-improve/track.new")
    for p in [p for p in b.c.rglob("*") if p.is_file()]: p.write_bytes(was[p]) if p in was else p.unlink()
    (b.c / "self-improve/track.keys").unlink(missing_ok=True); ok("the record adds no text to a session", said == [b.ask(x) for x in asks] and got.count("\n") >= 3, (said, got))
    t = time.time(); out = b.ask("what went wrong? " + "2026-12-09 12:00:01 ERROR module x, status 7: failed (again) " * 200 + " in the ledger"); t = time.time() - t
    ok("a request of 12 KB with notes that wait is answered within the hook's 5 seconds", t < 5 and "notes on ledger" in out, f"{t:.1f} s")

def cases_ps():
    b = PsBox(); b.start(); K, L = "Every virtual key needs a budget", "The nightly ledger lands in the bucket finance-raw"; one = lambda t: b.shown().get(t, (0, 0, 0))
    b.save("gateway", K); b.save("exports", L, "--found", "ls x"); b.save("on-call", "Alarms page the platform team first")
    b.ask("write a haiku about the sea"); a = b.read("self-improve/track.new"); b.ask("what is the budget here"); ok("one telling word of a topic is not a request about it, and one without any leaves nothing", one(K)[0] == 0 and not a, b.read("self-improve/track.new"))
    b.ask("give the new virtual key a budget"); ok("two telling words are", one(K)[0] == 1, b.read("self-improve/track.keys"))
    b.ask("GATEWAYS: which ones are down"); b.ask("who is on call\nthis week"); ok("so is the topic's name, in capitals, in the plural and as two words", (one(K)[0], one("Alarms page the platform team first")[0]) == (2, 1))
    b.ask("remove the note about the gateway"); b.ask("/self-improve:notes-show gateway"); b.ask("Remove this note from rules/gateway.md: x"); b.ask("gateway: what is on the notes page"); ok("a request to the plugin itself is not counted", one(K)[0] == 2)
    ok("track shows one topic and its record", f"- {K} (2026-12, told by user) [came up 2 times, last 2026-12-01]" in b.run("track", "gateway") and L not in b.run("track", "gateway"), b.run("track", "gateway"))
    b.put(b.c / "self-improve/settings.md", f"mode: auto\nno_save: {b.proj.as_posix()}\n"); b.ask("gateway again"); b.put(b.c / "self-improve/settings.md", "mode: auto\n"); ok("nothing is counted where saving is off", one(K)[0] == 2)
    b.turn_ends(); ok("the end of a turn moves the counts into the record", "2\t2026-12-01\t0\t0\t\t" + K in b.read("self-improve/track.tsv") and not b.read("self-improve/track.new"), b.read("self-improve/track.tsv"))
    b.day = "2027-02-03"; out = b.run("checked", stdin=f"- {L} (2026-12, found by Claude, check: `ls x`)\n{K}\n- {K} (2026-12, told by user)\nno such note\n")
    ok("checked: counted, the month of the found note is new, that of the told one stays", one(K)[2] == one(L)[2] == 1 and L + " (2027-02, found by Claude, check: `ls x`)" in b.read("rules/exports.md") and K + " (2026-12, told by user)" in b.read("rules/gateway.md"), b.read("rules/exports.md"))
    ok("checked: says how many, and names a line that is no note", "Noted as re-checked: 2 of 3." in out and "Not in the notes in these words: no such note" in out and "words: " + K not in out, out)
    win = "\ufeff" + MARK.replace("\n", "\r\n") + "# Win\r\n- Paths take a slash (%s, found by Claude, check: `x`)\r\n- A caf\u00e9 note (2026-01, told by user)"
    p = b.put(b.c / "rules/win.md", win % "2026-01"); b.run("checked", stdin="Paths take a slash\nA caf\u00e9 note\n"); ok("checked: a file with Windows line ends and a byte-order mark keeps its form", p.read_bytes().decode() == win % "2027-02" and one("A caf\u00e9 note")[2] == 1, p.read_bytes())
    F = "The fixture loader wants port 7001"; b.put(b.proj / "CLAUDE.local.md", f"- {F} (2026-12, told by user)\n"); b.start(); other = b.root / "other"; other.mkdir()
    b.ask("the fixture loader hangs", cwd=other.as_posix()); a = one(F)[0]; b.ask("the fixture loader hangs"); ok("a repo's own notes come up in that repo only", (a, one(F)[0]) == (0, 1), (a, one(F)))
    b.turn_ends(); b.ask("Please rotate nothing. CALL me when the ledger is quiet; on second thought, the nightly one: mustardseed"); got = b.read("self-improve/track.new"); ok("of a request only words are written down that the notes have, and only until the turn ends", "ledger" in got and "nightly" in got and not re.search("rotate|quiet|mustard|thought", got), got)
    Q = "Zebra crossings are painted in May"; b.save("alarms-nightly", Q); b.ask("the alarms were not nightly"); b.ask("alarms, nightly"); a = one(Q)[0]; b.ask("look at alarms nightly"); ok("a name of two words counts when they stand side by side", (a, one(Q)[0]) == (0, 1), (a, one(Q), b.read("self-improve/track.look")))
    word = "hunter" + "2Zq9xKp42LmW8"; b.put(b.c / "rules/vault.md", MARK + f"# Vault\n- The admin password is {word} (2026-12, told by user)\n- The vault is read by the platform team (2026-12, told by user)\n")
    b.start(); b.ask("who reads the vault"); b.turn_ends(); was = word in b.read("self-improve/track.tsv"); b.run("note", "vault", "--remove", "admin password", "--ok")
    ok("a removed line that held a secret leaves no trace in the record", was and not [p for p in (b.c / "self-improve").glob("track*") if word in p.read_text(errors="replace")], b.read("self-improve/track.tsv"))
    h = PsBox(); h.start(); by_hand(h)
    b.start(); said = b.ask("look at the gateway"); (b.c / "self-improve/track.look").unlink(); ok("the record adds no text to a session", said == b.ask("look at the gateway") and said, said)

def report():
    bad = [r for r in results if not r[1]]
    for n, _, d in bad: print("FAIL", n, "\n    ", d)
    print(f"{len(results) - len(bad)}/{len(results)} passed"); sys.exit(bool(bad))
if __name__ == "__main__":
    arg = lambda name, other: int(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else other
    seeds, first = arg("--seeds", 1 if NT else 2), arg("--first", 1)
    if "--powershell" in sys.argv: PsBox.shell = sys.argv[sys.argv.index("--powershell") + 1]
    with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as ex: played = ex.map(replay, range(first, first + seeds)); ex.submit(cases_ps if PsBox.shell else cases).result()
    for seed, (bad, done, got) in enumerate(played, first):
        total = [sum(x[i] for x in got.values()) for i in range(3)]
        ok(f"replay {seed}: 200 events, every count is the model's", not bad, bad)
        ok(f"replay {seed}: there was something to count", any(total) and done["undo"] > done.get("undo refused", 0) and (done.get("cold") or PsBox.shell), f"{total} {done}")
        print(f"replay {seed}: {done}; came up, corrected, re-checked in all: {total}")
    skill = lambda name: (PLUGIN / f"skills/{name}/SKILL.md").read_text(encoding="utf-8")
    ok("notes-show skill: shows the record", 'hooks/si.sh" track <topic>`' in skill("notes-show")); ok("notes-cleanup skill: gives what still holds to checked", 'hooks/si.sh" checked`' in skill("notes-cleanup"))
    report()
