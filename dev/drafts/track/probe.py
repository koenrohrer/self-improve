"""A track record per note. python3 -I probe.py <plugin of r> <plugin of v>, from the top of the repo, with SEED. Prints counts and times only.
200 random events go to r and v, each in a home of its own, and to a small model that knows only what the events mean. Every 20 events the counts that v shows are compared with the model's, and after every
event what r and v printed is compared. r cannot count a re-check: there the month is set by hand, as the skill had it before."""
import json, os, random, re, shutil, statistics as st, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
NT = os.name == "nt"; BASH = r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"; SEED = int(os.environ.get("SEED", "1")); rnd = random.Random(SEED)
TMP = Path(tempfile.mkdtemp(prefix="trk-")).resolve(); PLUG = {}
for arm, src in zip("rv", sys.argv[1:3]):          # both versions with one date on every file
    PLUG[arm] = TMP / f"plugin-{arm}"; shutil.copytree(src, PLUG[arm])
    for p in [PLUG[arm], *PLUG[arm].rglob("*")]: os.utime(p, (1.7e9, 1.7e9))
PLUG["c"] = TMP / "plugin-c"; shutil.copytree(PLUG["r"], PLUG["c"])          # r once more, to see how restless the machine is
class Home:
    def __init__(self, arm, name): self.plug, self.root = PLUG[arm], TMP / name; self.c, self.proj = self.root / "home/.claude", self.root / "proj"; self.day = "2026-12-01"; self.proj.mkdir(parents=True); self.put("self-improve/settings.md", "mode: auto\n")
    def put(self, rel, text): p = self.c / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(text.encode())
    def run(self, *a, stdin="", **f):
        env = {"HOME": str(self.root / "home"), "USERPROFILE": str(self.root / "home"), "SELF_IMPROVE_TODAY": self.day, "CLAUDE_PLUGIN_ROOT": self.plug.as_posix(), "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "PATH": os.environ["PATH"], **({"LANG": "en_US.UTF-8"} if sys.platform == "darwin" else {}), **{x: os.environ[x] for x in ("TEMP", "TMP", "SYSTEMROOT") if x in os.environ}}
        data = (json.dumps({"session_id": "s1", "cwd": self.proj.as_posix(), **f}) if f else stdin).encode(); t = time.perf_counter()
        q = subprocess.run([BASH, (self.plug / "hooks/si.sh").as_posix(), *a], input=data, capture_output=True, env=env, cwd=self.proj); self.ms = (time.perf_counter() - t) * 1000
        text = lambda b: b.decode("utf-8", "replace").replace("\r\n", "\n").replace(self.plug.as_posix(), "<P>").replace(self.root.as_posix(), "<H>").replace(str(self.root), "<H>"); return q.returncode, text(q.stdout), text(q.stderr)
TOPICS = ["portkey", "warehouse", "releases", "grafana", "onboarding", "invoices", "terraform", "working-style"]; WORDS = [a + b for a in ("bal", "cor", "dun", "fex", "gim", "hob", "jat", "kel", "lum", "nor", "pil", "rav", "sot", "tun", "vek", "wib") for b in ("ando", "erik", "ossa", "umin", "yple", "arto", "izen", "ulfo")]
R, V = Home("r", "r"), Home("v", "v"); pool = ThreadPoolExecutor(2); O = {"part": "replay", "seed": SEED, "events": 0, "notes compared": 0, "counts that differ": 0, "came up": 0, "corrected": 0, "re-checked": 0, "undone": 0, "undo refused": 0, "topics outside the session": 0}
X = {"part": "text", "seed": SEED, "answers compared": 0, "answers that differ": 0, "error text or another exit status": 0, "independent messages": 0, "messages answered differently": 0}
def both(*a, **k):          # the same call to r and v
    r, v = pool.map(lambda h: h.run(*a, **k), (R, V)); X["answers compared"] += 1; X["answers that differ"] += r[1] != v[1]; X["error text or another exit status"] += bool(v[2]) or r[0] != v[0]; return v[1]
def each(f): [f(h) for h in (R, V)]
def shown():
    got = {}; n = lambda w, s: int((re.search(w + r" (\d+) time", s) or [0, 0])[1])
    for l in V.run("track")[1].split("\n"):
        if m := re.match(r"- (.*) \(20\d\d-\d\d, (?:told|found).*\) \[([^\[]*)\]$", l): got[m[1]] = [n("came up", m[2]), n("corrected", m[2]), n("re-checked", m[2])]
    return got
files, rec, past, ids, words = {}, {}, [], 0, iter(rnd.sample(WORDS * 9, len(WORDS) * 9))
short = lambda n: re.match(r".* rule \d+", n)[0]          # the part of a note without letters that a command line on Windows may change
fresh = lambda: "The " + " ".join(next(words) for _ in range(4)) + f" rule {rnd.randrange(10**6)}" + rnd.choice(["", "", " für Köln", " – 5 €"]); cold = lambda t: (V.c / f"self-improve/notes/{t}.md").exists(); start = lambda: both("session-start", source="startup")
def carry(a, b, d):          # a was corrected to b (d = 1), or that was taken back (-1): the record goes along. Where the same sentence still stands in another topic, it keeps its own
    x = [max(i, j) for i, j in zip(rec.get(a, [0, 0, 0]), rec.get(b, [0, 0, 0]))]; x[1] = max(x[1] + d, 0); rec[b] = x
    if not any(a in files[t] for t in files): rec.pop(a, None)
def month(h, note):         # what the notes check did by hand before
    for p in [*(h.c / "rules").glob("*.md"), *(h.c / "self-improve/notes").glob("*.md")]:
        s = p.read_bytes().decode(); n = re.sub(r"(?m)^(- " + re.escape(note) + r" \()20\d\d-\d\d(, found)", lambda m: m[1] + h.day[:7] + m[2], s)
        if n != s: p.write_bytes(n.encode())
start()
for e in range(200):
    notes = [(t, n) for t in files for n in files[t]]; kind = rnd.choices(["ask", "add", "replace", "remove", "undo", "check", "rename", "budget", "start", "day", "move", "other"], [34, 14, 9, 5, 9, 7, 3, 4, 4, 4, 3, 4])[0]; O["events"] += 1
    if e < 4 or (not notes and kind not in ("start", "day", "budget")): kind = "add"
    if kind == "ask":
        named = rnd.sample(TOPICS[:-1], rnd.choice([1, 1, 2])); both("prompt", prompt=rnd.choice(["look at {} please", "why does {} fail on the second run", "add a flag for {}"]).format(" and ".join(named))); both("page-refresh", stop_hook_active=False)
        for n in {n for t in named for n in files.get(t, [])}: rec.setdefault(n, [0, 0, 0])[0] += 1          # one request counts once, also for a sentence that stands in both topics
    elif kind == "other":   # no topic, a request to the plugin itself, or a paused session: not counted
        t = rnd.choice(notes)[0]; w = rnd.randrange(3)
        if w == 0: both("prompt", prompt="write a haiku on the sea")
        if w == 1: both("prompt", prompt=f"/self-improve:notes-show {t}")
        if w == 2: both("pause", "quiet"); both("prompt", prompt=f"look at {t}", session_id="quiet")
    elif kind == "add": t, n = rnd.choice(TOPICS), fresh(); both("note", t, *(["--found", "grep x y"] if rnd.random() < .4 else []), stdin=n + "\n"); ids += 1; files.setdefault(t, []).append(n); past.append([ids, "add", t, None, n, 0])
    elif kind == "replace": t, n = rnd.choice(notes); m = fresh(); both("note", t, "--replace", short(n), stdin=m + "\n"); ids += 1; files[t][files[t].index(n)] = m; carry(n, m, 1); past.append([ids, "replace", t, n, m, 1])
    elif kind == "remove": t, n = rnd.choice(notes); both("note", t, "--remove", short(n)); ids += 1; files[t].remove(n); past.append([ids, "remove", t, n, None, 0])
    elif kind == "move": t, n = rnd.choice(notes); u = rnd.choice([x for x in TOPICS if x != t]); both("note", t, "--remove", short(n)); both("note", u, stdin=n + "\n"); ids += 2; files[t].remove(n); files.setdefault(u, []).append(n); past += [[ids - 1, "remove", t, n, None, 0], [ids, "add", u, None, n, 0]]
    elif kind == "undo" and past:
        c = rnd.choice(past[-6:])
        if "Undone: " not in both("undo", str(c[0])): O["undo refused"] += 1; continue
        O["undone"] += 1; ids += 1; past.remove(c); _, k, t, old, new, sign = c
        if k == "add": files[t].remove(new); past.append([ids, "remove", t, new, None, 0])
        if k == "remove": files.setdefault(t, []).append(old); past.append([ids, "add", t, None, old, 0])
        if k == "replace": files[t][files[t].index(new)] = old; carry(new, old, -sign); past.append([ids, "replace", t, new, old, -sign])
    elif kind == "check":
        some = [n for _, n in rnd.sample(notes, min(len(notes), rnd.choice([1, 2, 3])))]; q = V.run("checked", stdin="".join(f"- {n}\n" for n in some)); X["error text or another exit status"] += bool(q[2]) or q[0] != 0
        for n in some: month(R, n); rec.setdefault(n, [0, 0, 0])[2] += 1
    elif kind == "rename":  # by hand, in both; the history knows the old name only, so those changes are left alone from here on
        t = rnd.choice(notes)[0]; u = next((x for x in TOPICS[:-1] if not files.get(x)), None)
        if not u or t == "working-style" or any((h.c / d / f"{u}.md").exists() for h in (R, V) for d in ("rules", "self-improve/notes")): continue
        each(lambda h: [p.rename(p.with_name(f"{u}.md")) for d in ("rules", "self-improve/notes") if (p := h.c / d / f"{t}.md").exists()]); files[u] = files.pop(t); past = [c for c in past if c[2] not in (t, u)]; start()
    elif kind == "budget": b = rnd.choice([0, 600, 1500, 3000]); each(lambda h: h.put("self-improve/settings.md", f"mode: auto\nloaded_notes: {b}\n")); start(); O["topics outside the session"] = max(O["topics outside the session"], sum(map(cold, TOPICS)))
    elif kind == "start": start()
    elif kind == "day": d = f"{2026 + (int(V.day[5:7]) == 12)}-{int(V.day[5:7]) % 12 + 1:02d}-{rnd.randrange(1, 28):02d}"; each(lambda h: setattr(h, "day", d)); start()
    if e % 20 == 19:
        want = {n: rec.get(n, [0, 0, 0]) for t in files for n in files[t]}; got = shown(); O["notes compared"] += len(want); O["counts that differ"] += sum(want.get(n) != got.get(n) for n in {**want, **got})
for i, k in enumerate(("came up", "corrected", "re-checked")): O[k] = sum(x[i] for x in shown().values())
# made-up secrets that somebody wrote into a note by hand: gone from the record once the note is removed
Z = {"part": "removed secrets", "seed": SEED, "planted": 0, "were in the record": 0, "left in the record": 0}; z = Home("v", "z"); vals = ["".join(rnd.choice("abcdefghkmnpqrstuvwxyzABCDEFGHKMNPQRSTUVWXYZ23456789") for _ in range(17)) + "7Qz" for _ in range(5)]
z.put("rules/vault.md", "<!-- managed by self-improve -->\n# Vault\n" + "".join(f"- The admin password of host{i} is {v} (2026-12, told by user)\n" for i, v in enumerate(vals)) + "- The vault is read by the platform team (2026-12, told by user)\n")
held = lambda v: any(v.encode() in p.read_bytes() for p in (z.c / "self-improve").glob("track*")); z.run("session-start", source="startup"); z.run("prompt", prompt="who reads the vault"); z.run("page-refresh", stop_hook_active=False)
for i, v in enumerate(vals): Z["planted"] += 1; Z["were in the record"] += held(v); z.run("note", "vault", "--remove", f"admin password of host{i}", "--ok"); Z["left in the record"] += held(v)
# 200 messages somebody else wrote, and the time: homes with 8 loaded topics, 12 that wait and a repo with 6 notes
L = "gateway invoice ledger cluster schema retry webhook tenant region budget vendor payroll sandbox metric replica bucket quota digest scanner router".split()
def full(arm, name):
    h = Home(arm, name); h.put("self-improve/settings.md", "mode: auto\nloaded_notes: 8000\n"); (h.proj / "CLAUDE.local.md").write_bytes("".join(f"- Tests of part {j} need the {L[j]} fixture (2026-11, told by user)\n" for j in range(6)).encode())
    for i in range(20): h.put(("rules" if i < 8 else "self-improve/notes") + f"/topic{i}.md", "<!-- managed by self-improve -->\n# T\n" + "".join(f"- The {L[(i + j) % 20]} {L[(i * 3 + j) % 20]} of topic{i} goes to queue number {j} (2026-11, told by user)\n" for j in range(5)))
    h.run("session-start", source="startup"); return h
R, V = full("r", "fr"), full("v", "fv")
for m in json.loads(Path("evals/analysis/data/heldout.json").read_text(encoding="utf-8")): r, v = pool.map(lambda h: h.run("prompt", prompt=m["text"]), (R, V)); X["independent messages"] += 1; X["messages answered differently"] += r != v
ASK = {"ordinary": "add a verbose flag to the export command and a test for it", "names a loaded topic": "why does topic3 drop the last row of the report", "names a waiting topic": "look at topic12 before you change the job",
       "two telling words": "the ledger and the cluster disagree about the totals, find out why", "a fact": "fyi the invoices are closed on the third working day", "2 KB": "what went wrong here? " + "2026-12-09 12:00:01 ERROR module x failed with status 7 " * 36}
H = {"r": full("r", "tr"), "v": full("v", "tv"), "c": full("c", "tc")}
def times(text, arms, rounds):
    t = {a: [] for a in arms}
    for i in range(rounds):
        for a in arms[i % len(arms):] + arms[:i % len(arms)]: H[a].run("prompt", prompt=text); t[a].append(H[a].ms)
    return t
t = times(ASK["ordinary"], ["r", "v", "c"], 120); pairs = lambda a, b: round(st.median(y - x for x, y in zip(t[a], t[b])), 1)
T = {"part": "ordinary prompt, ms", "seed": SEED, "r": round(st.median(t["r"]), 1), "v": round(st.median(t["v"]), 1), "v - r, median of pairs": pairs("r", "v"), "r - r, median of pairs": pairs("r", "c")}
U = {"part": "other prompts, ms, median of pairs", "seed": SEED}
for name, text in list(ASK.items())[1:]: t = times(text, ["r", "v"], 24); U[name] = pairs("r", "v")
for x in (O, X, Z, T, U): print(json.dumps(x), flush=True)
shutil.rmtree(TMP, ignore_errors=True)
