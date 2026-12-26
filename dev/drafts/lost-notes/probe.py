#!/usr/bin/env python3
"""Experiment 328: probe.py <plugin of r> <plugin of v>, with SEED. No line of the notes is lost, and nothing that worked is refused or slower.
Every command of a random series runs twice from the same files: once with r, the joined 0.2.138 without the repairs, and once with v, which has them. The series goes on from what v left.
No model; made-up homes, repos, notes and keys. It judges its conditions itself and ends with 1 when one does not hold. The conditions stand in plan.md.

A line is lost when it is gone from every notes file and the answer does not name it, or when it is the user's own.
With TREES=0 the worktree part of the change is not asked: a note taught in a worktree may go with it, and conditions 7 and 8 are left out. Condition 2 then takes
losses put in on purpose: a told line is taken out of the files after a command, and the same comparison has to find it (without-worktrees.md).
A line has moved when it lies in another topic's file and the answer does not name it; asked of v alone."""
import collections, contextlib, json, os, random, re, shutil, statistics, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
DEV = Path(__file__).resolve().parents[2]; ARMS = dict(zip("rv", (Path(x).resolve() for x in sys.argv[1:3]))); SEED = int(os.environ.get("SEED", "1")); NT = os.name == "nt"; sys.argv = sys.argv[:1]; sys.path.insert(0, str(DEV))
import test_sync as ts, test_windows as tw
SERIES = int(os.environ.get("SERIES", "10" if NT else "40")); STEPS = 40; SYNCS = int(os.environ.get("SYNCS", "8" if NT else "30")); FIRST = 4 if NT else 10; SHELLS = ["Git Bash", "5.1", "7"] if NT else ["bash"]
TREES = os.environ.get("TREES", "1") != "0"; WORKERS = max(2, os.cpu_count() or 2); HEAD = "<!-- managed by self-improve -->\n"; wrong = []; top = Path(tempfile.mkdtemp(prefix="lost ")).resolve()
def hold(what, good, told):
    print(("ok   " if good else "FAIL ") + f"{what} | {str(told)[:1500]}", flush=True); good or wrong.append(what)
def git(at, *a): return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *a], cwd=at, capture_output=True, check=True).stdout
def rm(p):      # git's own files are read-only, which Windows does not delete
    def again(f, x, _): os.chmod(x, 0o700); f(x)
    if p.exists(): shutil.rmtree(p, onerror=again)

class World:
    """A made-up computer: a home, a repo with a worktree inside it, a folder of the user's own dotfiles. Always at the same path, as git writes that down."""
    def __init__(self, name, mode="auto"):
        self.t = top / name; self.now = self.t / "now"; self.h = self.now / "home"; self.c = self.h / ".claude"; self.repo = self.h / "repo"; self.tree = self.repo / ".claude/worktrees/x"; self.dot = self.h / "dotfiles/linked.md"
        for d in (self.c / "rules", self.c / "self-improve/notes", self.repo, self.dot.parent): d.mkdir(parents=True)
        self.set(mode, 400); git(self.repo, "init", "-q"); shutil.rmtree(self.repo / ".git/hooks", ignore_errors=True); git(self.repo, "commit", "-q", "--allow-empty", "-m", "one"); self.grow()
        self.dot.write_bytes((HEAD + "# Linked\n- F0 is kept in the dotfiles (2026-10, told by user)\n").encode()); (self.c / "rules/linked.md").symlink_to(Path("../../dotfiles/linked.md"))
    def set(self, mode, budget, more=""): (self.c / "self-improve/settings.md").write_bytes(f"mode: {mode}\nsecret_guard: on\nloaded_notes: {budget}\n{more}".encode())
    def grow(self): git(self.repo, "worktree", "add", "-q", "-f", ".claude/worktrees/x", "HEAD") if not self.tree.exists() else None
    def files(self): return [f for d in (self.c / "rules", self.c / "self-improve/notes", self.repo) if d.exists() for f in sorted(d.glob("*.md")) if not f.name.startswith("self-improve-") and f.exists()]
    def seen(self):      # every line and how often, wherever it lies now
        n = collections.Counter()
        for f in self.files(): n.update(l for l in f.read_bytes().decode().replace("\r", "").split("\n") if l.strip() and l != HEAD.strip() and not l.startswith("# "))
        return n
    def where(self):      # the same, with the topic a line lies in; <topic>-notes.md and the two folders are one topic
        n = collections.Counter()
        for f in self.files(): n.update(("repo's own" if f.parent == self.repo else f.stem.removesuffix("-notes"), l) for l in f.read_bytes().decode().replace("\r", "").split("\n") if l.strip() and l != HEAD.strip() and not l.startswith("# "))
        return n
    def bytes(self): return {f.relative_to(self.now).as_posix(): f.read_bytes() for f in self.files()}
    def env(self, arm): return {**{k: v for k, v in os.environ.items() if not k.startswith("CLAUDE") and k.upper() not in ("HOME", "PSMODULEPATH")}, "HOME": self.h.as_posix(), "USERPROFILE": str(self.h), "CLAUDE_PLUGIN_ROOT": ARMS[arm].as_posix(), "SELF_IMPROVE_TODAY": "2026-12-08"}
    def si(self, shell, arm, at, *a, facts=None):
        t = time.perf_counter()
        if "ash" in shell:
            q = subprocess.run([ts.BASH, (ARMS[arm] / "hooks/si.sh").as_posix(), *a], input=(facts or "").encode(), capture_output=True, cwd=at, env=self.env(arm), timeout=120); out, err = q.stdout.decode("utf-8", "replace"), q.stderr.decode("utf-8", "replace")
        else: _, out, err = tw.si(shell, ARMS[arm], self.env(arm), at, *a, facts=facts)
        return out.replace("\r", ""), err, time.perf_counter() - t

def gone(was, now, out): return [l for l in (was - now) if "told by user" not in l or not (m := re.search(r"\bF\d+ ", l)) or m[0] not in out]
def plant(w, was, out, r):      # a line that was there before the command is taken out by hand: -> is it found missing? None when there is no such line
    ls = sorted(l for l in set(was) & set(w.seen()) if re.search(r"\bF\d+ ", l) and l not in gone(was, w.seen(), out) and re.search(r"\bF\d+ ", l)[0] not in out)
    if not ls: return None
    l = r.choice(ls); keep = {f: f.read_bytes() for f in w.files()}
    for f, b in keep.items():
        if l.encode() in b: f.write_bytes(b"\n".join(x for x in b.split(b"\n") if l.encode() not in x))
    found = l in gone(was, w.seen(), out)
    for f, b in keep.items():
        if f.read_bytes() != b: f.write_bytes(b)
    return found

DID = re.compile(r"^(Saved|Removed|Undone)\b", re.M)
def series(shell, seed):      # -> what happened, counted, and what is wrong
    r = random.Random(f"{shell} {seed}"); w = World(f"{shell} {seed}".replace(" ", "-")); C = collections.Counter(); bad = []; secs = []; n = 0
    def facts_there(): return [m[0] for l in w.seen() if "told by user" in l for m in [re.search(r"\bF\d+ ", l)] if m]
    for step in range(STEPS):
        k = r.random(); there = facts_there(); a = None; at = w.repo; facts = None; tree = False
        if k < .30: n += 1; t = r.choice(["aa", "bb", "cc", "repo", "linked"]); a = ("note", t); facts = f"F{n} holds for this thing"
        elif k < .38: n += 1; a = ("note", "repo"); facts = f"F{n} was taught in the worktree"; at = w.tree; tree = True
        elif k < .48 and there: n += 1; a = ("note", r.choice(["aa", "bb", "repo", "linked"]), "--replace", r.choice(there)); facts = f"F{n} holds for this thing"
        elif k < .66 and there: a = ("note", r.choice(["aa", "bb", "repo", "linked"]), "--remove", r.choice(there))
        elif k < .78: a = ("undo",)
        elif k < .90 and w.files():      # the user types into a notes file
            f = r.choice(w.files()); n += 1; ls = f.read_bytes().decode().split("\n"); ls.insert(r.randrange(1, len(ls) + 1), r.choice([f"- H{n} typed by hand", f"H{n} a sentence", f"## H{n} a heading", ""])); f.write_bytes("\n".join(ls).encode()); C["typed"] += 1; continue
        elif k < .94:      # a file made by hand, also beside one of the same topic in the other folder
            n += 1; f = w.c / r.choice(["rules", "self-improve/notes"]) / (r.choice(["aa", "bb", "cc"]) + ".md")
            if not f.exists(): f.write_bytes(f"{HEAD}# Mine\n- H{n} by hand\n- F{n} is older (2026-10, told by user)\n".encode()); C["typed"] += 1
            continue
        elif "ash" in shell: w.set("auto", r.choice([0, 400, 3000]), r.choice(["", "pin: aa\n"])); a = ("session-start",); facts = json.dumps({"session_id": "s", "cwd": w.repo.as_posix()})
        if not a: continue
        was = w.seen(); place = w.where(); link = (w.c / "rules/linked.md").is_symlink(); before = w.t / "before"; rm(before); shutil.copytree(w.now, before, symlinks=True); got = {}
        order = "rv" if r.random() < .5 else "vr"
        for i, arm in enumerate(order):
            if i: w.now.rename(w.t / order[0]); before.rename(w.now)
            out, err, s = w.si(shell, arm, at, *a, facts=facts)
            if tree:      # Claude Code takes a clean worktree away when its session ends
                git(w.repo, "worktree", "remove", "--force", ".claude/worktrees/x")
            now = w.seen(); lost = gone(was, now, out)
            if TREES and tree and DID.search(out) and not any(f"F{n} " in l for l in now): lost.append(f"F{n}, gone with the worktree")
            moved = [] if tree else [f"{l}, no longer in {t}" for t, l in (place - w.where()) if now[l] >= was[l] and not ((m := re.search(r"\bF\d+ ", l)) and m[0] in out)]
            if link and not (w.c / "rules/linked.md").is_symlink(): lost.append("the link")
            if tree: w.grow()
            got[arm] = dict(out=out, err=err, s=s, did=bool(DID.search(out)), lost=lost, moved=moved, files=w.bytes())
        if order[1] == "r": rm(w.t / "old"); w.now.rename(w.t / "old"); (w.t / "v").rename(w.now)
        for x in ("r", "old"): rm(w.t / x)
        if not TREES and (seen := plant(w, was, got["v"]["out"], random.Random(f"plant {seed} {step}"))) is not None: C["put in"] += 1; C["put in and found"] += seen
        R, V = got["r"], got["v"]; C.update("r: " + ("the link" if x == "the link" else "gone with the worktree" if x.endswith("worktree") else "typed by hand" if "told by user" not in x else "a dated note") for x in set(R["lost"])); C["commands"] += 1; C["did"] += V["did"]; C["r lost"] += bool(R["lost"]); C["v lost"] += bool(V["lost"]); secs.append((R["s"], V["s"])); note = f"seed {seed} step {step} {a}"
        if V["lost"] or V["moved"] or V["err"]: bad.append(("lost", note, V["lost"] + V["moved"], V["out"][:300], V["err"][:300]))
        if R["did"] and not R["lost"] and not V["did"]: bad.append(("refused", note, V["out"][:300]))
        if not R["lost"] and not R["err"] and R["files"] != V["files"]: bad.append(("other files", note, {k: (R["files"].get(k), V["files"].get(k)) for k in {**R["files"], **V["files"]} if R["files"].get(k) != V["files"].get(k)}))
    return C, secs, bad

def shut(shell, i):      # a notes file that cannot be read: nothing that was in it is lost
    out = {}
    for arm in "rv":
        w = World(f"shut-{shell}-{i}-{arm}".replace(" ", "-")); f = [w.repo / "CLAUDE.local.md", w.c / "rules/aa.md"][i % 2]; body = f"{HEAD}# Mine\n- H{i} by hand\n- F{i} is older (2026-10, told by user)\n".encode(); f.write_bytes(body); me = os.environ.get("USERNAME", "")
        subprocess.run(["icacls", str(f), "/deny", me + ":(RD)"], check=True, capture_output=True) if NT else f.chmod(0)
        try: f.read_bytes(); closed = False
        except PermissionError: closed = True
        said = w.si(shell, arm, w.repo, "note", ["repo", "aa"][i % 2], facts=f"F{i + 90} is new")[0]
        with contextlib.suppress(Exception): subprocess.run(["icacls", str(f), "/remove:d", me], check=True, capture_output=True) if NT else f.chmod(0o600)
        left = f.read_bytes(); out[arm] = (closed, all(l in left for l in body.split(b"\n")), ("Saved:" in said) == any(f"F{i + 90} is new".encode() in x for x in w.bytes().values()), said[:80])      # the bash of a Windows administrator reads it all the same; then the note is saved beside what was there
    return out

def lock(shell):      # ask mode, from a session in the worktree: the main folder's notes and its other files
    r = random.Random(f"lock {shell} {SEED}"); w = World(f"lock-{shell}".replace(" ", "-"), "ask"); f = w.repo / "CLAUDE.local.md"; f.write_bytes(b"- the build needs docker (2026-12, told by user)\n"); m = w.repo.as_posix(); ps = "ash" not in shell; q = lambda p: f"'{p}'"
    ways = ["rm {}", "rm -f {}", "sed -i 1,9d {}", "mv {} /tmp/x.md", "cd /tmp; mv {} y", "echo x > {}"] + (["Remove-Item {}", "Move-Item {} C:/x.md", "Set-Content {} x", "'x' > {}", "Clear-Content {}"] if ps else ["truncate -s 0 {}", "printf 'a' >| {}", "cp other.md {}", "unlink {}"])
    fine = ["cat {}", "grep docker {} > out.txt", "git -C .. status"] + (["Get-Content {}"] if ps else ["head -3 {}"]); other = ["README.md", "app.py", "CLAUDE.md", "docs/notes.md"]
    jobs = [(c.replace("{}", q(p)), 1) for c in ways for p in (f"{m}/CLAUDE.local.md", "../../../CLAUDE.local.md")] + [(c.replace("{}", q(f"{m}/CLAUDE.local.md")), 0) for c in fine] + [(r.choice(ways).replace("{}", q(r.choice([m, "../../.."]) + "/" + r.choice(other))), 0) for _ in range(20)]
    def ask(arm, c, at=w.tree):
        g = tw.GUARD if ps else next(h["command"] for x in json.loads((ARMS[arm] / "hooks/hooks.json").read_text(encoding="utf-8"))["hooks"]["PreToolUse"] if "Bash" in x["matcher"].split("|") for h in x["hooks"] if "secret-guard" in h["command"])
        d = {"session_id": "s", "cwd": str(at), "hook_event_name": "PreToolUse", "tool_name": "PowerShell" if ps else "Bash", "tool_input": {"command": c}}
        if ps: return '"deny"' in tw.hook(shell, g, d, w.env(arm), at)[1]
        return b'"deny"' in subprocess.run([ts.BASH, "-c", g], input=json.dumps(d).encode(), capture_output=True, cwd=at, env=w.env(arm), timeout=60).stdout
    with ThreadPoolExecutor(WORKERS) as ex: home = list(ex.map(lambda j: not j[1] or "../../../" in j[0] or ask("v", j[0], w.repo), jobs)); jobs = [j for j, x in zip(jobs, home) if x]; gaps = len(home) - len(jobs)      # what the lock does not see from the main folder either is a gap of its own
    with ThreadPoolExecutor(WORKERS) as ex: got = {arm: list(ex.map(lambda j: ask(arm, j[0]), jobs)) for arm in "rv"}
    miss = {a: [c for (c, want), x in zip(jobs, got[a]) if want and not x] for a in "rv"}; much = [c for (c, want), x, y in zip(jobs, got["v"], got["r"]) if not want and x and not y]
    return sum(x for _, x in jobs), miss, sum(not x for _, x in jobs), much, gaps

def first_line(i):      # one computer's file loses its first line: the other computers keep the notes
    out = {}
    for arm in "rv":
        r = random.Random(f"first {SEED} {i}"); root = Path(tempfile.mkdtemp(prefix="fl-", dir=top)); how = r.choice(["folder", "copies", "git"]); was = ts.PLUGIN
        a, b, carry = ts.pair(root, how); a.plugin = b.plugin = ARMS[arm]
        for t in ("portkey", "jira", "vault"): a.note(t, *[f"F{j} of {t}" for j in range(r.randint(1, 3))])
        ts.settle(a, b, carry); before = b.lines(); f = a.path(r.choice(["portkey.md", "jira.md", "vault.md"])); f.write_bytes(f.read_bytes().split(b"\n", 1)[1]); ts.settle(a, b, carry); out[arm] = bool(before) and len(before) == 3 and b.lines() == before
    return out

with ThreadPoolExecutor(WORKERS) as ex:
    for sh in SHELLS:
        t0 = time.time(); got = list(ex.map(lambda i: series(sh, SEED * 1000 + i), range(SERIES))); C = sum((c for c, _, _ in got), collections.Counter()); bad = [b for _, _, x in got for b in x]; secs = [s for _, x, _ in got for s in x]; hit = sum(c["r lost"] > 0 for c, _, _ in got)
        print(f"{sh}: {SERIES} series, {dict(C)}, {round(time.time() - t0)} s", flush=True); of = lambda k: [b[1:] for b in bad if b[0] == k]
        hold(f"{sh}: 1. no line is lost or moved to another topic without a word, and no error printed", not of("lost"), f"{len(of('lost'))} times {of('lost')[:3]}")
        hold(f"{sh}: 2. the same series find losses in r", (hit >= SERIES // 4 if TREES or "ash" in sh else True) and (TREES or C["put in"] >= 10 * SERIES and C["put in"] == C["put in and found"]), f"in {hit} of {SERIES} series" + ("" if TREES else f"; put in on purpose {C['put in']}, found {C['put in and found']}"))
        hold(f"{sh}: 3. no save, removal or undo that worked is refused", not of("refused"), of("refused")[:3])
        hold(f"{sh}: 4. where r loses nothing, both leave the same bytes", not of("other files"), f"{len(of('other files'))} {of('other files')[:2]}")
        ratio = statistics.median(v / r for r, v in secs); hold(f"{sh}: 5. not slower: the median of v's time over r's is at most 1.10", ratio <= 1.10, f"{ratio:.3f}, medians {statistics.median(r for r, _ in secs):.3f} s and {statistics.median(v for _, v in secs):.3f} s, {len(secs)} pairs")
        if NT or os.geteuid() != 0:
            x = list(ex.map(lambda i: shut(sh, i), range(6))); hold(f"{sh}: 6. a notes file that is closed to the user keeps every line, and what is said to be saved is saved", all(y["v"][0] and y["v"][1] and y["v"][2] for y in x), f"lines lost by r in {sum(not y['r'][1] for y in x)} of 6, by v in {sum(not y['v'][1] for y in x)}; {x[0]['v']} {x[1]['v']}")
        if not TREES: continue
        many, miss, calm, much, gaps = lock(sh); hold(f"{sh}: 7. ask mode, from a worktree: what is refused from the main folder is refused there too, for the main folder's notes", not miss["v"] and gaps <= 4, f"of {many}, and {gaps} not seen from the main folder either: r lets {len(miss['r'])} through, v {len(miss['v'])} {miss['v'][:4]}"); hold(f"{sh}: 8. and no other command is refused that r lets through", not much, f"{len(much)} of {calm} {much[:4]}")
    def one(i):
        out = {}
        for arm in ("rv", "vr")[i % 2]: t = time.perf_counter(); out[arm] = (*ts.series(SEED * 1000 + i, ARMS[arm]), time.perf_counter() - t)
        return out
    x = list(ex.map(one, range(SYNCS))); hold("sync: 9. every random series of two computers ends as the model says", not any(y["v"][0] for y in x), f"wrong in r {sum(bool(y['r'][0]) for y in x)}, in v {sum(bool(y['v'][0]) for y in x)} of {SYNCS} {[y['v'][0] for y in x if y['v'][0]][:1]}")
    ratio = statistics.median(y["v"][2] / y["r"][2] for y in x); hold("sync: 10. not slower: the median of v's time over r's is at most 1.10", ratio <= 1.10, f"{ratio:.3f}")
    x = list(ex.map(first_line, range(FIRST))); hold("sync: 11. a lost first line on one computer deletes nothing on the other", all(y["v"] for y in x), f"kept by r in {sum(y['r'] for y in x)} of {FIRST}, by v in {sum(y['v'] for y in x)}")
with contextlib.suppress(Exception): rm(top)
print("passed" if not wrong else f"NOT PASSED: {wrong}"); sys.exit(bool(wrong))
