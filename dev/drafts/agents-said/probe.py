#!/usr/bin/env python3
"""Experiment 355: probe.py <plugin b> <plugin v>. After the first repo note, does the reply say so exactly when an AGENTS.md is no longer loaded in some session, does it name one that is really lost, and does the step it gives bring all of them back?
b is the plugin without the change, v the same with it. The real Claude Code from PATH says what a session is given, with the stand-in for the model's server from ../worktree-agents/probe.py. Made-up homes and repos. The conditions stand in plan.md."""
import sys
from pathlib import Path
b, v = sys.argv[1:3]; sys.argv[1:] = [b, b, v]; there = Path(__file__).resolve().parents[1] / "worktree-agents/probe.py"; __file__ = str(there)      # it finds the test files from its own place
exec(compile(there.read_text(encoding="utf-8").split("\njobs = [")[0], str(there), "exec"))
import re, statistics, time
WORLDS = int(os.environ.get("WORLDS", "40")); L = "CLAUDE.local.md"; SAYS = "no longer loads"; STEP = ("In /config, Project instructions (instructionFiles): claude-md-and-agents-md loads", "that setting holds for all of the user's repos.")
BOTH = {"pluginConfigs": {"cc-plugin-agents-md@builtin": {"options": {"instructionFiles": "claude-md-and-agents-md"}}}}; KINDS = {"-": ({A: 1}, {}, {}, None)}
PLACE = {"": ".", "packages/": "packages", f"{S}/": S, f"{X}/": X, f"{X}/packages/": f"{X}/packages", f"{X}/{S}/": f"{X}/{S}"}; Z = ".worktrees/z"; PLACE[f"{Z}/"] = Z; DIRS = ["^", *PLACE]; PLACE.update({"docs/": "docs", f"{X}/docs/": f"{X}/docs"})      # ^: the folder above the repo; docs: a subfolder with no file of its own
class Repo(World):
    def __init__(self, name, arm, shell):
        super().__init__(name, "-", arm, shell); self.git("worktree", "add", "-q", Z); [(self.main / d / A).unlink() for d in (".", X, Z)]; self.marks = []
        for p in PLACE.values(): (self.main / p).mkdir(parents=True, exist_ok=True)
    def at(self, f): return self.h / "work" / f[1:] if f.startswith("^") else self.main / f
    def put(self, f): g = self.at(f); g.parent.mkdir(parents=True, exist_ok=True); m = f"RULE<{f}>"; self.marks.append(m); g.write_bytes(f"{m}\n".encode())
    def tracked(self):
        for d in (X, Z, "."): subprocess.run(["git", "add", "-A", "--", ".", *([":!.claude/worktrees", ":!.worktrees"] if d == "." else [])], cwd=self.main / d, env=self.env(), capture_output=True, check=True)
def make(i, arm, shell):      # a repo drawn at random: the same for every arm and shell
    rnd = random.Random(f"{SEED} {i}"); w = Repo(f"w{i}{arm}{SHELLS.index(shell)}", arm, shell); some = rnd.choice([.05, .15, .4]); made = []
    for d in DIRS:
        for f in (A, D):
            if rnd.random() < (some / 2 if d == "^" else some): w.put(d + f); made.append(d + f)
        if rnd.random() < .2:
            f = d + rnd.choice([C, ".claude/CLAUDE.md"]); made.append(f)
            if rnd.random() < .7: w.put(f)
            else: w.at(f).parent.mkdir(parents=True, exist_ok=True); w.at(f).write_text(rnd.choice(["", NONE, "---\na: b\n---\n"])); made[-1] += " without text"
    if rnd.random() < .1: made.append("both are loaded"); (w.c / "settings.json").write_text(json.dumps(BOTH))
    w.tracked(); return w, made, rnd.choice([".", ".", S, X])
def rules(w): return {p: w.session(p)[0] for p in PLACE.values()}
def world(i):
    r = {"said": {}, "file": {}}
    for s in SHELLS:
        for arm in "bv":
            w, r["made"], r["at"] = make(i, arm, s)
            if (s, arm) == (SHELLS[0], "v"): before = rules(w)
            r["said"][s, arm] = w.note("NOTE-MARK the deploy goes out on Monday", r["at"]); r["file"][s, arm] = [(p, (w.main / p / L).read_bytes()) for p in (".", X) if (w.main / p / L).exists()]
            if (s, arm) == (SHELLS[0], "v"):
                after = rules(w); r["lost"] = {p: sorted(before[p] - after[p]) for p in before if before[p] - after[p]}; keep = w.c / "settings.json"
                if not keep.exists(): keep.write_text(json.dumps(BOTH))
                now = rules(w); r["still"] = {p: sorted(before[p] - now[p]) for p in before if before[p] - now[p]}
            if arm == "v": r.setdefault("path", {})[s] = [f for f in r["made"] if f"{w.at(f).as_posix().split(w.name + '/')[1]}" in r["said"][s, arm].replace("\\", "/")]
    return r
with ThreadPoolExecutor(max(2, os.cpu_count() or 2)) as ex: R = list(ex.map(world, range(WORLDS)))
RARE = [r for r in R if r["lost"] and all(m.startswith("RULE<^") for l in r["lost"].values() for m in l) and any(f in (C, ".claude/CLAUDE.md") for f in r["made"])]; R = [r for r in R if r not in RARE]      # an AGENTS.md above a repo with a CLAUDE.md, lost in a worktree only: a named limit
lose = [r for r in R if r["lost"]]; says = lambda r, s, arm: [l for l in r["said"][s, arm].splitlines() if SAYS in l and "/config" in l]
print(subprocess.run([EXE, "--version"], capture_output=True, text=True).stdout.strip(), len(R), "repos, and", len(RARE), "of the rare kind left out; the first note takes an AGENTS.md from a session in", len(lose), flush=True)
show = lambda bad: (len(bad), [(r["made"], r["at"], r["lost"], says(r, SHELLS[0], "v")) for r in bad[:3]])
for s in SHELLS:
    hold(f"{s}: 0. the test sees the fault: rules are lost in at least a quarter of the repos and not in at least a quarter, and b is silent in at least five that lose", len(lose) * 4 >= len(R) and (len(R) - len(lose)) * 4 >= len(R) and sum(not says(r, s, "b") for r in lose) >= 5, (len(lose), sum(not says(r, s, "b") for r in lose)))
    bad = [r for r in lose if not says(r, s, "v") or any(x not in l for l in says(r, s, "v") for x in STEP)]; hold(f"{s}: 1. where a session loses an AGENTS.md the reply says so, with the step and that it holds for all repos", not bad, show(bad))
    bad = [r for r in R if not r["lost"] and says(r, s, "v")]; hold(f"{s}: 2. where none is lost it says nothing of it", not bad, show(bad))
    bad = [r for r in lose if says(r, s, "v") and not any("Its first line" in l for l in says(r, s, "v")) and not any(f"RULE<{f}>" in sum(r["lost"].values(), []) for f in r["path"][s])]; hold(f"{s}: 3. the file it names is one that is lost", not bad, show(bad))
    more = [r for r in R if r["file"][s, "b"] != r["file"][s, "v"]]; print(f"     {s}: v adds the line in", len(more), "repos", flush=True)
    bad = [r for r in R if not r["file"][s, "v"] or r in more and not (r["at"] == X and [(p, re.sub(rb"\A(@(\.claude/)?AGENTS\.md\n)+\n", b"", t)) for p, t in r["file"][s, "v"]] == r["file"][s, "b"] and C in " ".join(f for f in r["made"] if not f.startswith((X, Z, "^"))))]; hold(f"{s}: 5. b and v write the same bytes, but for the line @AGENTS.md in a worktree beside a main folder with a CLAUDE.md", not bad, show(bad))
bad = [r for r in R if r["still"]]; hold("4. with the setting the reply names, every rule is given again", not bad, (len(bad), [(r["made"], r["still"]) for r in bad[:3]]))
def big(s):      # how long the first note takes in a repo of 20,000 files
    out = {"b": [], "v": []}; ws = {}
    for arm in "bv":
        w = ws[arm] = Repo(f"big{arm}{SHELLS.index(s)}", arm, s)
        for i in range(20000): f = w.main / f"src/d{i % 200}/f{i}.txt"; f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(b"x")
        for i in range(50): f = w.main / f"src/d{i}/{A}"; f.write_bytes(b"x\n")
        w.tracked()
    for i in range(16):
        for arm in ("bv", "vb")[i % 2]: w = ws[arm]; (w.main / L).unlink(missing_ok=True); t = time.time(); w.note(f"fact {i}", "."); out[arm].append((time.time() - t) * 1000)
    return {a: round(statistics.median(x)) for a, x in out.items()}
for s in SHELLS: ms = big(s); hold(f"{s}: 6. the first note in a repo of 20,000 files and 50 AGENTS.md takes at most half a second longer", ms["v"] <= ms["b"] + 500, ("ms", ms))
shutil.rmtree(top, ignore_errors=True); print("passed" if not wrong else f"NOT PASSED: {wrong}"); sys.exit(bool(wrong))
