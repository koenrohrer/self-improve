"""Experiment 363: edits from the notes page behind a long text. python3 -I probe.py <plugin of r> <plugin of v>, with SEED.
Each message goes through the prompt hook, as Claude Code calls it, with r and with v, in a made-up home folder of its own. The text in front comes from this repo's documents and from made-up code, logs and other letters; how long it is, is drawn by chance. No model, no account."""
import json, os, random, shutil, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
NT = os.name == "nt"; SEED = int(os.environ.get("SEED", "1")); BASH = "/bin/bash" if not NT else r"C:\Program Files\Git\bin\bash.exe"; R = random.Random(SEED); KEY = "k" * 24; HEAD = "Save these edits from my notes page ("
ARMS = {a: Path(p).resolve() for a, p in zip("rv", sys.argv[1:3])}; ROOT = Path(tempfile.mkdtemp(prefix="behind-")).resolve(); REPO = Path(__file__).resolve().parents[3]
SKIP = ("channel", "tick>", "teammate", "cross-session", "agent-message", "notification", "side-sessions", "system-reminder", "<ide", "<command", "<local", HEAD)      # a tag of another session in front of the edits is experiment 358
DOCS = [l for f in sorted((REPO / "docs").glob("*.md")) for l in f.read_text(encoding="utf-8").splitlines() if l and not any(s in l for s in SKIP)]
def line(kind):
    if kind == "docs": return R.choice(DOCS)[:900]
    if kind == "code": return R.choice(["  if (a < b && c > d) { return \"x\\n\"; }", "<div class=\"row\"><b>name</b> <br> </div>", "const m: Map<String, List<Integer>> = new Map()", "\tprintf '%s\\n' \"$x\" | sed 's/a/b/'", "<li>one</li><li>two</li>"])
    if kind == "plain": return R.choice(["we wait for the build and it is slow today", "| a      | 12     | ok     |", "        return self.x", "the gateway answers late, so I looked at the log"])      # no "<" anywhere
    if kind == "log": return f"2026-12-{R.randrange(1, 29)} 09:{R.randrange(10, 60)} <warn> cache miss for key={R.randrange(9999)} in C:\\tmp\\x"
    return R.choice(["Größe zählt, und zwar überall", "Voilà, déjà vu à l'école", "日本語のテキストです", "Привет, как дела?", "ok 👍🏽 passt"])
esc = lambda t: len(json.dumps(t, ensure_ascii=False)) - 2
wide = lambda t: len(json.dumps(t, ensure_ascii=False).encode()) - 2      # as bash counts without a UTF-8 locale, in Git Bash on GitHub's Windows for one: in bytes
def filler(n, count=esc, only=None):      # up to n signs as they stand in the hook's JSON
    out, size, kind = [], 0, only or R.choice(["docs", "code", "log", "letters", "mixed", "plain"])
    while True:
        l = line(kind if kind != "mixed" else R.choice(["docs", "code", "log", "letters"])); size += count(l + "\n")
        if size > n: return kind, "\n".join(out) + "\n"
        out.append(l)
NOTES = ["The gateway address is 192.168.7.20", "Dana owns the budget", "Prefer List<String> over arrays & sets"]
UTF = "en_US.UTF-8" if sys.platform == "darwin" else "C.UTF-8"
def ask(arm, i, mk, mode="ask", loc=UTF, n=2):      # (edits applied, notes as they were, what was said, error, ms), with n edits; ended after 5 s, as Claude Code does
    h = ROOT / f"{arm}{i}"; d = h / ".claude"
    for x in ("rules", "self-improve"): (d / x).mkdir(parents=True)
    (d / "self-improve/settings.md").write_bytes(f"mode: {mode}\n".encode()); (d / "self-improve/page.key").write_bytes((KEY + "\n").encode()); note = d / "rules/things.md"; L = [f"- {x} (2026-10, told by user)" for x in NOTES + [f"Fact number {k} is here" for k in range(n - 2)]]
    note.write_bytes(("<!-- managed by self-improve -->\n# Things\n" + "\n".join(L) + "\n").encode()); old = note.read_bytes()
    e = lambda key=KEY: f"{HEAD}{key}):\n#z0 change {note.as_posix()}\nold {L[0]}\nnew The gateway is green\n#z1 remove {note.as_posix()}\nold {L[1]}\n" + "".join(f"#z{k + 2} change {note.as_posix()}\nold {x}\nnew Fact {k} is new\n" for k, x in enumerate(L[3:])) + "End of the edits."
    q = json.dumps({"session_id": "5f0c-probe", "transcript_path": (d / "x.jsonl").as_posix(), "cwd": h.as_posix(), "permission_mode": "default", "hook_event_name": "UserPromptSubmit", "prompt": mk(e)}, ensure_ascii=False).encode()
    a = ARMS[arm]; env = {**{k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}, "HOME": h.as_posix(), "USERPROFILE": str(h), "CLAUDE_PLUGIN_ROOT": a.as_posix(), "SELF_IMPROVE_TODAY": "2026-12-26", "LC_ALL": loc}; t0 = time.perf_counter()
    with tempfile.TemporaryFile() as fi, tempfile.TemporaryFile() as fo, tempfile.TemporaryFile() as fe:      # files, because a child of an ended call would keep a pipe open
        fi.write(q); fi.seek(0); p = subprocess.Popen([BASH, (a / "hooks/si.sh").as_posix(), "prompt"], stdin=fi, stdout=fo, stderr=fe, env=env, cwd=h)
        try: p.wait(5)
        except subprocess.TimeoutExpired: p.kill(); p.wait(); shutil.rmtree(h, ignore_errors=True); return False, False, "no answer in 5 s", True, 5000.0
        ms = (time.perf_counter() - t0) * 1000; fo.seek(0); fe.seek(0); p.stdout, p.stderr = fo.read(), fe.read()
    bad = bool(p.stderr.strip()) or p.returncode != 0
    if b"page-edit`" in p.stdout: p2 = subprocess.run([BASH, (a / "hooks/si.sh").as_posix(), "page-edit"], capture_output=True, env=env, cwd=h); bad = bad or bool(p2.stderr.strip()) or p2.returncode != 0
    now = note.read_text(encoding="utf-8"); said = "long" if b"behind a long text" in p.stdout else "tag" if b"inside <" in p.stdout else "applied" if b"pasted edits from the notes page, and the plugin saves them" in p.stdout else ""
    res = "gateway is green" in now and "Dana" not in now and NOTES[2] in now and all(f"Fact {k} is new" in now for k in range(n - 2)), note.read_bytes() == old, said, bad, ms; shutil.rmtree(h, ignore_errors=True); return res
J = []      # (kind, what has to happen: applied, long (not applied, and said), tag (refused, and said) or "" (nothing, and nothing said), message, what the text was)
def add(kind, want, n, make, only=None):
    k, f = filler(n, esc if n > 20500 else wide, only); J.append((kind, want, lambda e, f=f: make(f, e), f"{k} {esc(f)}"))
for _ in range(16): add("up to 4,000 signs", "applied", R.randrange(0, 3400), lambda f, e: f + e())
for _ in range(40): add("4,000 to 19,000", "applied", R.randrange(4200, 19000), lambda f, e: f + e() + R.choice(["", "\nthanks"]))
for _ in range(16): add("4,000 to 19,000, plain text without a tag", "applied", R.randrange(4200, 19000), lambda f, e: f + e(), "plain")
for _ in range(24): add("20,500 to 60,000", "long", R.randrange(21500, 60000), lambda f, e: f + "x" * max(0, 20500 - esc(f)) + "\n" + e())
for _ in range(6): add("200,000 to 500,000", "long", R.randrange(210000, 500000), lambda f, e: f + e())
for _ in range(16): add("someone else, 4,000 to 19,000", "tag", R.randrange(4200, 18500), lambda f, e: "<message from=\"bot\">\n" + f + e() + "\n</message>")
for _ in range(8): add("sent by Claude Code, any length", "", R.randrange(4200, 40000), lambda f, e: "<task-notification>\n" + f + e() + "\n</task-notification>")
for _ in range(8): add("the key of another page, over 20,500", "", R.randrange(21500, 40000), lambda f, e: f + "x" * max(0, 20500 - esc(f)) + "\n" + e("z" * 24))
with ThreadPoolExecutor(int(os.environ.get("POOL", "4"))) as pool: G = list(pool.map(lambda x: ask(x[2], x[0], x[1][2], ("ask", "auto")[x[0] % 2], (UTF, "C")[x[0] // 2 % 2]), [(i, j, a) for i, j in enumerate(J) for a in "rv"]))
r, v = G[::2], G[1::2]; head = {"seed": SEED, "system": sys.platform}; right = lambda g, want: g[2] == want and (g[0] if want == "applied" else g[1])
for k in dict.fromkeys(j[0] for j in J):
    n = [i for i, j in enumerate(J) if j[0] == k]; print(json.dumps({"part": k, **head, "of": len(n), "r": sum(right(r[i], J[i][1]) for i in n), "v": sum(right(v[i], J[i][1]) for i in n), "errors": sum(v[i][3] for i in n), "wrong": [f"{J[i][3]}: {v[i][2] or 'nothing said'}" for i in n if not right(v[i], J[i][1])][:9]}), flush=True)
def times(name, n, make, edits=2):      # v's own time, and against r
    m = [{a: ask(a, f"t{i}", make, n=edits)[4] for a in ("rv" if i % 2 else "vr")} for i in range(n)]
    print(json.dumps({"part": "time", "what": name, **head, "pairs": n, "r": round(statistics.median(x["r"] for x in m), 1), "v_less_r": round(statistics.median(x["v"] - x["r"] for x in m), 2), "v_longest": round(max(x["v"] for x in m)), "v_cut_off": sum(x["v"] >= 5000 for x in m)}), flush=True)
times("a request", 151 if NT else 488, lambda e: "run the tests"); D = "\n".join(DOCS); D = (D * (1 + 500000 // len(D)))[:500000]; times("a request of 500,000 signs without edits", 15, lambda e: D)
tags = ("<b>row</b> <br> a <i>x</i>\n" * 900)[:18500]; prose = D[:15000]; times("edits behind 18,500 signs full of tags", 15, lambda e: tags + "\n" + e()); times("edits behind 15,000 signs of prose", 15, lambda e: prose + "\n" + e())
times("12 edits behind 18,500 signs full of tags", 15, lambda e: tags + "\n" + e(), 12); times("12 edits behind 15,000 signs of prose", 15, lambda e: prose + "\n" + e(), 12)
shutil.rmtree(ROOT, ignore_errors=True)
