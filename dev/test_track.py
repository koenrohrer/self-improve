#!/usr/bin/env python3
"""Tests for hooks/lib/track.sh, the track record of each note. Run: python3 dev/test_track.py [--seeds N]

The core is a replay: 200 random events (requests, saves, corrections, removals, undos, re-checks, files renamed by hand, topics that move
out of the session and back, new sessions) are sent to the real script and, beside it, to a small model in Python that knows only what the
events mean. Every 20 events and at the end the counts the script shows for every note have to be the model's."""
import json, os, random, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
NT = os.name == "nt"; BASH = os.environ.get("TEST_BASH", r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash")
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

seeds = int(sys.argv[sys.argv.index("--seeds") + 1]) if "--seeds" in sys.argv else 1 if NT else 2
with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as ex: played = list(ex.map(replay, range(1, seeds + 1)))
for seed, (bad, done, got) in enumerate(played, 1):
    total = [sum(x[i] for x in got.values()) for i in range(3)]
    ok(f"replay {seed}: 200 events, every count is the model's", not bad, bad)
    ok(f"replay {seed}: there was something to count", all(total) and len(got) >= 8 and done.get("undo", 0) > done.get("undo refused", 0) and done.get("cold", 0), f"{total} {done}")
    print(f"replay {seed}: {done}; came up, corrected, re-checked in all: {total}")

bad = [r for r in results if not r[1]]
for n, _, d in bad: print("FAIL", n, "\n    ", d)
print(f"{len(results) - len(bad)}/{len(results)} passed"); sys.exit(bool(bad))
