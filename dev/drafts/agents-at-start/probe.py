#!/usr/bin/env python3
"""Experiment 355: probe.py <plugin b> <plugin v>. Rules in AGENTS.md that a CLAUDE.local.md keeps Claude Code from loading: does the plugin give them at the start of a session, all of them, once, and nothing else?
b is the plugin without the change, v the same with it. What a session is given before there is a notes file is the measure; the real Claude Code from PATH says it, with the stand-in for the model's server from ../worktree-agents/probe.py. Made-up homes and repos. The conditions stand in plan.md."""
import sys
from pathlib import Path
b, v = sys.argv[1:3]; sys.argv[1:] = [b, b, v]; there = Path(__file__).resolve().parents[1] / "worktree-agents/probe.py"; __file__ = str(there)      # it finds the test files from its own place
exec(compile(there.read_text(encoding="utf-8").split("\njobs = [")[0], str(there), "exec"))
import statistics, time
WORLDS = int(os.environ.get("WORLDS", "40")); L = "CLAUDE.local.md"; SAYS = "that Claude Code leaves out here"; BOTH = {"pluginConfigs": {"cc-plugin-agents-md@builtin": {"options": {"instructionFiles": "claude-md-and-agents-md"}}}}; KINDS = {"-": ({A: 1}, {}, {}, None)}; START = (".", S, X, f"{X}/{S}")
DIRS = ["^", "", "packages/", f"{S}/", ".claude/worktrees/", f"{X}/", f"{X}/packages/", f"{X}/{S}/"]      # ^: the folder above the repo
class World(World):
    def __init__(self, name):
        super().__init__(name, "-", "v", "-"); (self.main / A).unlink(); (self.main / X / A).unlink(); self.marks = []
        for p in START: (self.main / p).mkdir(parents=True, exist_ok=True)
    def at(self, f): return self.h / "work" / f[1:] if f.startswith("^") else self.main / f
    def put(self, f, more=""): g = self.at(f); g.parent.mkdir(parents=True, exist_ok=True); m = f"RULE<{f}>"; self.marks.append(m); g.write_bytes(f"{m}\n{more}".encode())
    def session(self, p, arm=None):      # -> all that a session there is given
        self.n += 1; k = f"{self.name}-{self.n}"; HEARD[k] = ""; e = {**self.env(), "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{srv.server_port}", "ANTHROPIC_API_KEY": "not-a-key", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", "DISABLE_AUTOUPDATER": "1"}
        q = subprocess.run([EXE, "-p", f"SESSION-{k}. hello", "--model", "claude-sonnet-5-6", *(["--plugin-dir", str(ARMS[arm])] if arm else [])], env=e, cwd=self.main / p, capture_output=True, timeout=240, stdin=subprocess.DEVNULL); got = HEARD.pop(k); assert got, (k, q.stdout[-300:], q.stderr[-300:]); return got
    def start(self, p, arm, shell):      # -> what the plugin's hook says at the start of a session there
        plug = ARMS[arm]; c = next(h["command"] for g in json.loads((plug / "hooks/hooks.json").read_text(encoding="utf-8"))["hooks"]["SessionStart"] for h in g["hooks"] if "session-start" in h["command"]); e = {**self.env(), "CLAUDE_PLUGIN_ROOT": plug.as_posix(), "CLAUDE_PROJECT_DIR": (self.main / p).as_posix()}
        d = {"session_id": "s-1", "cwd": str(self.main / p), "hook_event_name": "SessionStart", "source": "startup"}
        if "ash" in shell: q = subprocess.run([ts.BASH, "-c", c], input=json.dumps(d).encode(), capture_output=True, cwd=self.main / p, env=e, timeout=60); return q.stdout.decode("utf-8", "replace") + q.stderr.decode("utf-8", "replace")
        _, out, err = tw.hook(shell, c, d, e, self.main / p); return out + err
    def seen(self, text): return sorted(m for m in self.marks for _ in range(text.count(m)))
def world(i):      # a repo drawn at random
    rnd = random.Random(f"{SEED} {i}"); w = World(f"w{i}"); made = []
    for d in DIRS:
        for f in (A, D):
            if rnd.random() < .45: w.put(d + f); made.append(d + f)
        if rnd.random() < .13: f = d + rnd.choice([C, ".claude/CLAUDE.md"]); made.append(f); w.put(f) if rnd.random() < .7 else (w.at(f).parent.mkdir(parents=True, exist_ok=True), w.at(f).write_text(rnd.choice(["", NONE, "---\na: b\n---\n"])))
    if rnd.random() < .1: made.append("both are loaded"); (w.c / "settings.json").write_text(json.dumps(BOTH))
    r = {"made": made, "before": {p: w.seen(w.session(p)) for p in START}, "quiet": {(p, s): SAYS in w.start(p, "v", s) for p in START for s in SHELLS}}
    r["notes"] = notes = rnd.sample([""] * 4 + DIRS, 1) if rnd.random() < .8 else rnd.sample(["", X + "/", S + "/", "^"], 2)
    for d in notes:
        own = [f for f in (A, D) if (w.at(d + f)).exists()] if rnd.random() < .8 else []; w.at(d + L).write_text("".join(f"@{f}\n" for f in own) + "\n- a note (2026-12, told by user)\n")
    r["bare"] = {p: w.seen(w.session(p)) for p in START}; r["given"] = {(p, s): w.seen(w.start(p, "v", s)) for p in START for s in SHELLS}; return r
with ThreadPoolExecutor(max(2, os.cpu_count() or 2)) as ex: R = list(ex.map(world, range(WORLDS)))
gone = lambda r, p: [m for m in r["before"][p] if m not in r["bare"][p]]      # the line @AGENTS.md can also bring in one that was not loaded before: that is not the plugin's start
print(subprocess.run([EXE, "--version"], capture_output=True, text=True).stdout.strip(), len(R), "repos,", sum(bool(gone(r, p)) for r in R for p in START), "of", len(R) * 4, "sessions lose rules without the change", flush=True)
hold("the test sees the fault: rules are missing without the change in at least a fifth of the sessions", sum(bool(gone(r, p)) for r in R for p in START) >= len(R) * 4 / 5, "")
for s in SHELLS:
    bad = [(r["made"], r["notes"], p, r["before"][p], r["bare"][p], r["given"][p, s]) for r in R for p in START if r["given"][p, s] != gone(r, p)]; hold(f"{s}: 1. the plugin gives exactly the rules that Claude Code gave before the notes and does not give after them, each once", not bad, (len(bad), bad[:3]))
    bad = [(r["made"], p) for r in R for p in START if r["quiet"][p, s]] + [(r["made"], p) for r in R for p in START if not gone(r, p) and r["given"][p, s]]; hold(f"{s}: 2. where nothing is missing the plugin says nothing of it", not bad, bad[:3])
def long(job):      # long files, beside the team's shared notes at their longest
    s, sizes, team = job; w = World("-".join(map(str, ("l", SHELLS.index(s), len(sizes), sum(sizes), int(team)))));
    if team: t = w.h / "team"; t.mkdir(); (t / "one.md").write_bytes(b"team line\n" * 295 + b"TEAM-END\n"); (w.c / "self-improve/settings.md").write_text(f"mode: auto\nsecret_guard: on\ncompany_notes: {t.as_posix()}\n")
    fs = [f"{X}/{A}", f"{X}/{D}", f"^{A}"][:len(sizes)]
    for f, n in zip(fs, sizes): w.put(f, "".join(f"a rule {i:05d}\n" for i in range((n - 60) // 13)) + f"END<{f}>\n")
    (w.main / L).write_text("- a note (2026-12, told by user)\n"); text = w.start(X, "v", s); app = w.session(X, "v") if s == SHELLS[0] else text; whole = [f for f in fs if f"RULE<{f}>" in app and f"END<{f}>" in app]; paths = [f for f in fs if f not in whole and w.at(f).as_posix() in app.replace("\\\\", "/")]
    return job, len(text), whole, paths, sorted(whole + paths) == sorted(fs) and ("Too long to show here" in app) == bool(paths) and (not team or s not in ("bash", "Git Bash") or "TEAM-END" in app) and (sum(sizes) > 4000 or not paths) and len(text) < 9500
jobs = [(s, z, t) for s in SHELLS for z in ((900,), (3900,), (4300,), (40000,), (1900, 1900), (2100, 2100), (2400, 9000, 1400)) for t in (False, True)]
with ThreadPoolExecutor(max(2, os.cpu_count() or 2)) as ex: G = list(ex.map(long, jobs))
for s in SHELLS: g = [x for x in G if x[0][0] == s]; hold(f"{s}: 3. up to 4,000 characters come whole, and a file that does not fit is named, to be read first; beside the team's notes too, and the whole stays under 9,500", all(x[4] for x in g), [(x[0][1:], x[1], x[2], x[3]) for x in g if not x[4]] or f"the longest text of the hook: {max(x[1] for x in g)} characters")
def first(job):      # rows 102 and 109: the first note, taught in the main folder, in whole sessions with the plugin
    kind, arm = job; w = World(f"f{arm}{kind}"); fs = [A, f"{X}/{A}", f"{S}/{A}", f"{X}/{S}/{A}"] + ([C] if kind else []); [w.put(f) for f in fs]; before = {p: w.seen(w.session(p, arm)) for p in START}; w.arm = arm; w.shell = SHELLS[0]; said = w.note("NOTE-MARK the deploy goes out on Monday", ".");
    while "did not finish" in said: time.sleep(20); said = w.note("NOTE-MARK the deploy goes out on Monday", ".")      # row 104: a lock left behind, for a minute at most
    after = {p: w.session(p, arm) for p in START}
    return job, all(w.seen(after[p]) == before[p] for p in START), all("NOTE-MARK" in after[p] for p in START), said
with ThreadPoolExecutor(max(2, os.cpu_count() or 2)) as ex: F = list(ex.map(first, [(k, a) for k in (0, 1) for a in "bv"]))
hold("4. whole sessions: after a first note in the main folder the rules and the note are loaded in the main folder, a subfolder and a worktree; without the change they are not", all(ok_ == (j[1] == "v") and n for j, ok_, n, _ in F), F)
for s in SHELLS:      # what it costs at each start of a session, where nothing is missing and where three files are
    w = World(f"c{SHELLS.index(s)}"); [w.put(f) for f in (f"{X}/{A}", f"{X}/{D}", f"{X}/{S}/{A}")]; ms = {}
    for what in ("nothing missing", "three files missing"):
        if what[0] == "t": (w.main / L).write_text("- a note (2026-12, told by user)\n")
        t = {"b": [], "v": []}
        for i in range(24):
            for a in ("bv", "vb")[i % 2]: x = time.perf_counter(); w.start(f"{X}/{S}", a, s); t[a].append((time.perf_counter() - x) * 1000)
        ms[what] = [round(statistics.median(t[a]), 1) for a in "bv"]
    hold(f"{s}: 5. the start of a session takes at most a tenth longer, or 15 ms", all(y <= max(x * 1.10, x + 15) for x, y in ms.values()), f"ms without and with it: {ms}")
shutil.rmtree(top, ignore_errors=True); print("passed" if not wrong else f"NOT PASSED: {wrong}"); sys.exit(bool(wrong))
