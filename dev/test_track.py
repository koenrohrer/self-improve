#!/usr/bin/env python3
"""Tests for hooks/lib/track.sh, the track record of each note. Run: python3 dev/test_track.py [--seeds N] [--first SEED]

The core is a replay: 200 random events (requests, saves, corrections, removals, undos, re-checks, files renamed by hand, topics that move
out of the session and back, new sessions) are sent to the real script and, beside it, to a small model in Python that knows only what the
events mean. Every 20 events and at the end the counts the script shows for every note have to be the model's."""
import json, os, random, re, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
NT = os.name == "nt"; BASH = os.environ.get("TEST_BASH", r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash")
sys.path.insert(0, str(Path(__file__).resolve().parent)); import planted
PLUGIN = Path(__file__).resolve().parent.parent / "plugin"; results = []
def ok(name, cond, detail=""): results.append((name, bool(cond), str(detail)))

class Box:
    """A throwaway home folder and repo."""
    def __init__(self, plugin=PLUGIN):
        self.root = Path(tempfile.mkdtemp(prefix="trk-")).resolve(); self.c = self.root / "home/.claude"; self.proj = self.root / "proj"; self.plugin = plugin
        self.day = "2026-12-01"; self.proj.mkdir(parents=True); self.put(self.c / "self-improve/settings.md", "mode: auto\n")
    def put(self, p, text): p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(text.encode()); return p
    def read(self, rel): p = self.c / rel; return p.read_bytes().decode() if p.exists() else ""
    def run(self, *args, stdin="", env=None):
        e = {"HOME": str(self.root / "home"), "USERPROFILE": str(self.root / "home"), "SELF_IMPROVE_TODAY": self.day, "CLAUDE_PLUGIN_ROOT": self.plugin.as_posix(), "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1",
             "SELF_IMPROVE_STEER": "full", "PATH": os.environ["PATH"], **{x: os.environ[x] for x in ("TEMP", "TMP", "SYSTEMROOT") if x in os.environ}, **(env or {})}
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

# ---- 200 events, replayed
TOPICS = ["portkey", "warehouse", "releases", "grafana", "onboarding", "invoices", "terraform", "working-style"]
WORDS = [a + b for a in ("bal", "cor", "dun", "fex", "gim", "hob", "jat", "kel", "lum", "nor", "pil", "rav", "sot", "tun", "vek", "wib") for b in ("ando", "erik", "ossa", "umin", "yple", "arto", "izen", "ulfo")]
def replay(seed, events=200):
    rnd = random.Random(seed); b = Box(); words = iter(rnd.sample(WORDS * 9, len(WORDS) * 9)); b.start()
    files = {}            # topic -> its notes, in order
    rec = {}              # a note's words -> [came up, corrected, re-checked]
    past = []             # changes that still stand or are undos: [id, kind, topic, old, new, sign]
    checks = {}; ids = 0; done = {}
    def fresh(): return "The " + " ".join(next(words) for _ in range(4)) + f" rule {rnd.randrange(10**6)}"
    def cold(t): return (b.c / f"self-improve/notes/{t}.md").exists()
    def all_notes(): return [(t, n) for t in files for n in files[t]]
    def same(where):
        want = {n: tuple(rec.get(n, (0, 0, 0))) for _, n in all_notes()}; got = b.shown()
        if got != want: checks.setdefault("bad", f"seed {seed}, event {where}: " + str({k: (want.get(k), got.get(k)) for k in {**want, **got} if want.get(k) != got.get(k)})[:900])
    for e in range(events):
        kind = rnd.choices(["ask", "add", "replace", "remove", "undo", "check", "rename", "budget", "start", "day", "move", "other"], [34, 14, 9, 5, 9, 7, 3, 4, 4, 4, 3, 4])[0]
        notes = all_notes()
        if e < 4 or (not notes and kind not in ("start", "day", "budget")): kind = "add"
        done[kind] = done.get(kind, 0) + 1
        if kind == "ask":                     # names one or two topics, or one that has no notes
            named = rnd.sample(sorted(set(TOPICS) - {"working-style"}), rnd.choice([1, 1, 2]))
            b.ask(rnd.choice(["look at {} please", "why does {} fail on the second run", "add a flag for {}"]).format(" and ".join(named))); b.run("page-refresh", stdin=json.dumps({"session_id": "s1", "cwd": b.proj.as_posix()}))
            for t in named:
                for n in files.get(t, []): rec.setdefault(n, [0, 0, 0])[0] += 1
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
            t, n = rnd.choice(notes); m = fresh(); out = b.save(t, m, "--replace", n); ids += 1
            if "(replaced: " not in out: checks.setdefault("bad", f"seed {seed}: replace said {out}")
            files[t][files[t].index(n)] = m; r = rec.pop(n, [0, 0, 0]); r[1] += 1; rec[m] = r; past.append([ids, "replace", t, n, m, 1])
        elif kind == "remove":
            t, n = rnd.choice(notes); b.run("note", t, "--remove", n); ids += 1; files[t].remove(n); past.append([ids, "remove", t, n, None, 0])
        elif kind == "move":                  # to another topic, as the notes check does it: removed here, saved there
            t, n = rnd.choice(notes); u = rnd.choice([x for x in TOPICS if x != t]); b.run("note", t, "--remove", n); b.save(u, n); ids += 2; files[t].remove(n); files.setdefault(u, []).append(n)
            past += [[ids - 1, "remove", t, n, None, 0], [ids, "add", u, None, n, 0]]
        elif kind == "undo":
            if not past: continue
            c = rnd.choice(past[-6:]); out = b.run("undo", str(c[0]))
            if "Undone: " not in out: done["undo refused"] = done.get("undo refused", 0) + 1; continue
            ids += 1; past.remove(c); _, k, t, old, new, sign = c
            if k == "add": files[t].remove(new); past.append([ids, "remove", t, new, None, 0])
            if k == "remove": files.setdefault(t, []).append(old); past.append([ids, "add", t, None, old, 0])
            if k == "replace": files[t][files[t].index(new)] = old; r = rec.pop(new); r[1] -= sign; rec[old] = r; past.append([ids, "replace", t, new, old, -sign])
        elif kind == "check":
            some = rnd.sample(notes, min(len(notes), rnd.choice([1, 2, 3]))); out = b.run("checked", stdin="".join(f"- {n} (2026-01, told by user)\n" for _, n in some))
            for _, n in some: rec.setdefault(n, [0, 0, 0])[2] += 1
        elif kind == "rename":                # by hand; what the history says of the old name can no longer be undone, so it is left alone
            t = rnd.choice(notes)[0]; u = next((x for x in TOPICS if not files.get(x) and x != "working-style"), None)
            if not u or t == "working-style" or cold(u) or (b.c / f"rules/{u}.md").exists(): continue
            d = b.c / ("self-improve/notes" if cold(t) else "rules"); (d / f"{t}.md").rename(d / f"{u}.md"); files[u] = files.pop(t); past = [c for c in past if c[2] not in (t, u)]; b.start()
        elif kind == "budget": b.put(b.c / "self-improve/settings.md", f"mode: auto\nloaded_notes: {rnd.choice([0, 600, 1500, 3000])}\n"); b.start(); done["cold"] = max(done.get("cold", 0), sum(map(cold, TOPICS)))
        elif kind == "start": b.start(f"s{e}")
        elif kind == "day": b.day = f"{2026 + (int(b.day[5:7]) == 12)}-{int(b.day[5:7]) % 12 + 1:02d}-{rnd.randrange(1, 28):02d}"; b.start()
        if e % 20 == 19: same(e)
    same("end"); got = b.shown()
    return checks.get("bad", ""), done, got

# ---- what counts, one case at a time
MARK = "<!-- managed by self-improve -->\n"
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
    b.day = "2027-02-03"; out = b.run("checked", stdin=f"- {L} (2026-12, found by Claude, check: `ls x`)\n{K}\nno such note\n")
    ok("checked: counted, the month of the found note is new, that of the told one stays", one(K)[2] == one(L)[2] == 1 and L + " (2027-02, found by Claude, check: `ls x`)" in b.read("rules/exports.md") and K + " (2026-12, told by user)" in b.read("rules/gateway.md"), b.read("rules/exports.md"))
    ok("checked: says how many, and names a line that is no note", "Noted as re-checked: 2 of 3." in out and "Not in the notes in these words: no such note" in out, out)
    win = "\ufeff" + MARK.replace("\n", "\r\n") + "# Win\r\n- Paths take a slash (%s, found by Claude, check: `x`)\r\n- A caf\u00e9 note (2026-01, told by user)"
    p = b.put(b.c / "rules/win.md", win % "2026-01"); b.run("checked", stdin="Paths take a slash\nA caf\u00e9 note\n")
    ok("checked: a file with Windows line ends and a byte-order mark keeps its form", p.read_bytes().decode() == win % "2027-02" and one("A caf\u00e9 note")[2] == 1, p.read_bytes())
    # one repo's own notes count there only
    F = "The fixture loader wants port 7001"; b.put(b.proj / "CLAUDE.local.md", f"- {F} (2026-12, told by user)\n"); b.start(); other = b.root / "other"; other.mkdir()
    b.ask("the fixture loader hangs", cwd=other.as_posix()); a = one(F)[0]; b.ask("the fixture loader hangs"); ok("a repo's own notes come up in that repo only", (a, one(F)[0]) == (0, 1), (a, one(F)))
    if not NT: (b.root / "link").symlink_to(b.proj); b.put(b.c / "self-improve/repos.list", f"{b.root}/link\n{b.proj}\n"); ok("a repo that is also reached through a link is listed once", b.run("track").count(F) == 1, b.run("track"))
    # a secret that somebody wrote into a note by hand is not kept here once the note is gone
    word = "hunter" + "2Zq9xKp42LmW8"; b.put(b.c / "rules/vault.md", MARK + f"# Vault\n- The admin password is {word} (2026-12, told by user)\n- The vault is read by the platform team (2026-12, told by user)\n")
    b.start(); b.ask("who reads the vault"); b.start("s2"); was = word in b.read("self-improve/track.tsv"); b.run("note", "vault", "--remove", "admin password", "--ok")
    ok("a removed line that held a secret leaves no trace in the record", was and not [p for p in (b.c / "self-improve").glob("track*") if word in p.read_text(errors="replace")], b.read("self-improve/track.tsv"))
    # no text in the session, and a long request in time
    b.put(b.c / "self-improve/notes/ledger.md", MARK + "# L\n- Every ledger row has a tenant (2026-12, told by user)\n"); b.start(); asks = ["add a flag to the export", "look at the gateway", "fix the ledger", "fyi the budget is monthly"]
    was = {p: p.read_bytes() for p in b.c.rglob("*") if p.is_file()}; said = [b.ask(x) for x in asks]; got = b.read("self-improve/track.new")
    for p in [p for p in b.c.rglob("*") if p.is_file()]: p.write_bytes(was[p]) if p in was else p.unlink()
    (b.c / "self-improve/track.keys").unlink(missing_ok=True); ok("the record adds no text to a session", said == [b.ask(x) for x in asks] and got.count("\n") >= 3, (said, got))
    t = time.time(); out = b.ask("what went wrong? " + "2026-12-09 12:00:01 ERROR module x, status 7: failed (again) " * 200 + " in the ledger"); t = time.time() - t
    ok("a request of 12 KB with notes that wait is answered within the hook's 5 seconds", t < 5 and "notes on ledger" in out, f"{t:.1f} s")

# ---- notes that may be out of date
OVER = ["Use the backup VPN until 2026-10-15",
         "The Berlin office is closed through October 31",
         "Marta stands in for Jonas from October 5 to November 13, 2026",
         "The migration window runs from 2026-11-02 to 2026-11-06, no schema changes then",
         "Freeze on the pricing tables until the end of November",
         "The trial license of the diagram tool expires on Nov 30",
         "The discount code for partners is valid until 1 December 2026",
         "Only for October 2026: weekly numbers go to the interim lead",
         "For the rest of October send invoices to the shared inbox",
         "The old login page stays online till mid November 2026",
         "Interim rule for Q4 2025 and Q1 2026, ends 31 March 2026",
         "Mira is on parental leave until December 1st",
         "Keep the feature flag new_checkout on until the 12th of October",
         "The temporary parking permits end on October 20",
         "Through the end of Q3 2026 all travel needs a second approval",
         "Pilot with the Leeds team, ends November 27, 2026"]
HOLDS = ["The contract with the hoster runs until 2027-06-30",
         "Jonas is on leave until January 15",
         "Since 2026-03-01 every invoice has a reference number",
         "The office was in Hamburg until October 2025, now it is in Kiel",
         "Deploys are blocked until the smoke test passes",
         "Tickets stay open until the customer confirms",
         "Reports cover the month through the last working day",
         "The fiscal year ends on January 31",
         "Numbers before 2025-07-01 come from the old system",
         "The certificate was renewed on 2026-08-02",
         "Keep logs of 2026-09 for the audit",
         "The parser stops at the end of the line",
         "In October 2025 we moved to the new warehouse",
         "Q4 planning starts in the first week of September",
         "The freeze every December runs from the 20th to New Year",
         "Version 12.1 is supported until December 2027",
         "Interns start every year in October and stay from October 1 to November 30",
         "The audit was done from 2026-09-07 to 2026-09-11",
         "The rollout moved from 2026-10-05 to 2026-11-02, everyone is on it"]
def stale():
    b = Box(); b.day = "2026-12-21"; p = b.put(b.c / "rules/dates.md", MARK + "# D\n" + "".join(f"- {x} (2026-09, told by user)\n" for x in OVER + HOLDS)); before = p.read_bytes(); named = b.run("stale").split("\n\n")[0]
    ok("stale: a note that says until when it holds is named once that day is over", all(f"- {x} (" in named for x in OVER), [x for x in OVER if f"- {x} (" not in named])
    ok("stale: other days are left alone", not any(f"- {x} (" in named for x in HOLDS), [x for x in HOLDS if f"- {x} (" in named]); ok("stale: nothing is changed", p.read_bytes() == before)
    b = Box(); b.day = "2026-12-21"; rnd = random.Random(5)
    for i in range(20): b.put(b.c / f"rules/t{i}.md", MARK + f"# T{i}\n" + "".join(f"- The {' '.join(rnd.sample(WORDS, 5))} goes to queue {i * 20 + j} (2026-{rnd.randrange(1, 12):02d}, told by user)\n" for j in range(20)))
    t = time.time(); out = b.run("stale"); t = time.time() - t; ok("stale: 400 notes in 20 files are looked through within 20 seconds, and 30 older ones at most are shown", t < 20 and 1 <= ("\n" + out).count("\n[") <= 30, f"{t:.1f} s"); print(f"stale on 400 notes: {t:.1f} s")
    b = Box(); b.start(); out = b.run("stale"); ok("stale: with no notes it says so", out.startswith("No note has run out"), out)
    skill = (PLUGIN / "skills/notes-cleanup/SKILL.md").read_text(encoding="utf-8")
    ok("notes-cleanup skill: starts from the script's list, and nothing goes without a yes, in auto mode too", 'hooks/si.sh" stale` from the repo' in skill and "**Nothing is removed without the user's yes, in auto mode too.**" in skill and "remove the line." not in skill and 'hooks/si.sh" checked`' in skill and "keep the line, however old" in skill)
    ok("notes-show skill: shows the record", 'hooks/si.sh" track <topic>`' in (PLUGIN / "skills/notes-show/SKILL.md").read_text(encoding="utf-8"))
def sets(name):
    s, g, notes, out = planted.score(PLUGIN.parent / f"dev/drafts/planted/{name}.json"); plain = sum(n["label"] == "stale" and n["kind"] != "contradicted" for n in notes)
    return name, len(s), sum(n["paired"] for n in notes), len(g), plain, out

arg = lambda name, other: int(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else other
seeds, first = arg("--seeds", 1 if NT else 2), arg("--first", 1)
with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as ex:
    played = ex.map(replay, range(first, first + seeds)); rest = [ex.submit(cases), ex.submit(stale)]; scored = ex.map(sets, ["tune", "held-a", "held-c"])
    for f in rest: f.result()
for name, s, pairs, g, plain, out in scored:
    ok(f"planted notes, {name}: at least 18 of 20 are named or stand beside the note that contradicts them", s + pairs >= 18, out[-900:])
    ok(f"planted notes, {name}: what ran out, is gone or is unused is named, and at most 1 of 40 good ones", s >= plain and g <= 1, f"{s} of {plain}, {g} good")
    print(f"planted notes, {name}: {s} named, {pairs} beside the newer note, {g} good ones named")
for seed, (bad, done, got) in enumerate(played, first):
    total = [sum(x[i] for x in got.values()) for i in range(3)]
    ok(f"replay {seed}: 200 events, every count is the model's", not bad, bad)
    ok(f"replay {seed}: there was something to count", all(total) and len(got) >= 8 and done.get("undo", 0) > done.get("undo refused", 0) and done.get("cold", 0), f"{total} {done}")
    print(f"replay {seed}: {done}; came up, corrected, re-checked in all: {total}")

bad = [r for r in results if not r[1]]
for n, _, d in bad: print("FAIL", n, "\n    ", d)
print(f"{len(results) - len(bad)}/{len(results)} passed"); sys.exit(bool(bad))
