#!/usr/bin/env python3
"""Tests for dev/ci.py and dev/scope.py, with a made-up gh that answers from a file per question, and for dev/release.py ship and dev/check.py --changed in made-up repos. Nothing is asked of GitHub. Run: python3 dev/test_ci.py"""
import json, os, subprocess, sys, tempfile
from pathlib import Path
CI = Path(__file__).resolve().parent / "ci.py"; results = []
def ok(name, cond, detail=""): results.append((name, bool(cond), str(detail)))
GH = """#!/usr/bin/env python3
import json, os, sys
d = os.environ["GH_DIR"]; path = sys.argv[2]; n = int(open(d + "/n").read()); steps = json.load(open(d + "/steps"))
s = steps[min(n, len(steps) - 1)]
if path.endswith("/logs"): print("2026-12-08T00:00:00.0Z fine\\n2026-12-08T00:00:00.0Z FAIL the made-up check\\n2026-12-08T00:00:00.0Z      its detail"); sys.exit()
if "/jobs?" in path:
    open(d + "/n", "w").write(str(n + 1)); page = int(path.rsplit("=", 1)[1]); js = [dict(id=i, name=f"job {i}", status="completed" if c else "in_progress", conclusion=c) for i, c in enumerate(s["jobs"])]
    print(json.dumps(dict(total_count=len(js), jobs=js[(page - 1) * 100:page * 100]))); sys.exit()
if s == "down": open(d + "/n", "w").write(str(n + 1)); sys.exit(1)
if "head_sha=" in path: print(json.dumps(dict(workflow_runs=[dict(id=7)] if s["jobs"] else []))); open(d + "/n", "w").write(str(n + (not s["jobs"]))); sys.exit()
print(json.dumps(dict(status="completed" if s.get("end") else "in_progress", conclusion=s.get("end"))))
"""
def run(steps, *a):
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); (d / "gh").write_text(GH); (d / "gh").chmod(0o755); (d / "n").write_text("0"); (d / "steps").write_text(json.dumps(steps))
        q = subprocess.run([sys.executable, str(CI), *a], capture_output=True, text=True, env={**os.environ, "PATH": f"{d}{os.pathsep}{os.environ['PATH']}", "GH_DIR": str(d), "CI_EVERY": "0"}, timeout=60)
        return q.returncode, q.stdout + q.stderr, int((d / "n").read_text())
S, F, R = "success", "failure", None
wait = [dict(jobs=[S, R, R]), dict(jobs=[S, F, R]), dict(jobs=[S, F, S], end=F)]
c, o, n = run(wait, "7"); ok("it stops at the first failure, while another job still runs", c == 1 and n == 2 and "1 passed, 1 failed, 1 not finished" in o, (c, n, o))
ok("and shows the job and its FAIL lines", "FAILED job 1" in o and "FAIL the made-up check" in o and "its detail" in o and "fine" not in o, o)
c, o, n = run(wait, "7", "--all"); ok("--all waits for the rest, and says each failure once", c == 1 and n == 3 and o.count("FAILED job 1") == 1 and "0 not finished" in o, (c, n, o))
c, o, n = run([dict(jobs=[S, R]), dict(jobs=[S, "skipped"], end=S)], "7"); ok("all passed: 0, and only when the run is over", c == 0 and n == 2, (c, n, o))
c, o, n = run([dict(jobs=[S, "cancelled"], end="cancelled")], "7"); ok("a cancelled run is no pass", c == 2 and "cancelled" in o, (c, o))
c, o, n = run([dict(jobs=[S] * 120 + [R]), dict(jobs=[S] * 120 + [F])], "7"); ok("a failure on the second page of jobs is seen", c == 1 and "FAILED job 120" in o, (c, o))
c, o, n = run(["down", "down", dict(jobs=[S], end=S)], "7"); ok("GitHub away for a moment is waited out", c == 0, (c, o))
c, o, n = run(["down"], "7"); ok("GitHub away for good is no pass", c == 2 and "does not answer" in o, (c, o))
c, o, n = run([dict(jobs=[]), dict(jobs=[S], end=S)]); ok("without a number it finds the run of the commit, also when it starts late", c == 0, (c, o))
c, o, n = run([dict(jobs=[])]); ok("no run is no pass", c == 2 and "no run for" in o, (c, o))
c, o, n = run([dict(jobs=[S, S, "skipped"], end=S)], "7"); ok("a job that was not needed is not called passed", c == 0 and "2 passed" in o and "1 not needed" in o, (c, o))

# which checks a commit needs: a made-up repo, and a gh that knows which commits passed
SCOPE = CI.parent / "scope.py"; ASKED = """#!/usr/bin/env python3
import json, os, re, sys
if os.environ.get("DOWN"): sys.exit(1)
sha = re.search("head_sha=([0-9a-f]+)", sys.argv[2])[1]
print(json.dumps(dict(workflow_runs=[dict(id=1, head_sha=sha, conclusion="success", event=e) for s, e in json.loads(os.environ["PASSED"]) if s == sha])))
"""
with tempfile.TemporaryDirectory() as d:
    d = Path(d); repo = d / "r"; repo.mkdir(); (d / "gh").write_text(ASKED); (d / "gh").chmod(0o755)
    env = {**{k: v for k, v in os.environ.items() if not k.startswith("GITHUB_")}, "PATH": f"{d}{os.pathsep}{os.environ['PATH']}"}
    def git(*a): return subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@example.com", "-c", "commit.gpgsign=false", *a], cwd=repo, capture_output=True, text=True, check=True).stdout.strip()
    def commit(f, text):
        (repo / f).parent.mkdir(parents=True, exist_ok=True); (repo / f).write_text(text); git("add", "-A"); git("commit", "-qm", f); return git("rev-parse", "HEAD")
    def full(*passed, **more):
        q = subprocess.run([sys.executable, str(SCOPE)], cwd=repo, capture_output=True, text=True, env={**env, "PASSED": json.dumps([p if isinstance(p, tuple) else (p, "push") for p in passed]), **more}); return q.stdout.strip()
    ALL, FEW = "full=true", "full=false"; git("init", "-q"); commit("plugin/.claude-plugin/plugin.json", '{"version": "0.2.9"}'); a = commit("plugin/x.sh", "1")
    ok("scope: code that never passed gets every check", full() == ALL); ok("scope: the same commit again, after it passed, does not", full(a) == FEW)
    ok("scope: a run started by hand gets every check", full(a, GITHUB_EVENT_NAME="workflow_dispatch") == ALL); ok("scope: GitHub away means every check", full(a, DOWN="1") == ALL)
    ok("scope: a pull request's run is no proof, it tested another commit", full((a, "pull_request")) == ALL)
    for f in ("evals/analysis/E1.md", "docs/limits.md", "dev/HANDOFF.md", "README.md", "dev/drafts/x/probe.py", "assets/a.svg"): b = commit(f, "1"); ok(f"scope: {f} alone needs no other check", full(a) == FEW, f)
    ok("scope: and the next one builds on a run that had only the docs", full(b) == FEW)
    for f in ("plugin/skills/a/SKILL.md", "plugin/README.md", "dev/test_si.py", "dev/planted/README.md", "evals/harness/sim.py", ".github/workflows/checks.yml", ".claude-plugin/marketplace.json", "new/notes.md", "new.txt"):
        was = git("rev-parse", "HEAD"); now = commit(f, "2"); ok(f"scope: a change to {f} gets every check", full(a, was) == ALL, f); commit("docs/limits.md", f); ok(f"scope: also when only the docs changed after it ({f})", full(a, was) == ALL and full(a, was, now) == FEW, f)
    was = git("rev-parse", "HEAD"); (repo / "CHANGELOG.md").write_text("9"); git("add", "-A"); git("commit", "-qm", "0.2.9: a release"); now = git("rev-parse", "HEAD")
    ok("scope: a release gets every check, also when only the changelog changed since they passed", full(was) == ALL); ok("scope: but not a second time on the same commit", full(was, now) == FEW)
    c = commit("docs/limits.md", "after"); ok("scope: a docs commit after the release builds on it", full(now) == FEW)
    git("rm", "-q", "new.txt"); git("commit", "-qm", "gone"); ok("scope: a file taken away gets every check", full(git("rev-parse", "HEAD~1")) == ALL)

# ship in a made-up repo with a bare origin beside it; its checks, its audit and claude are stand-ins, git is the real one
CLAUDE = """#!/bin/sh
[ "$2" = update ] || exit 0
mkdir -p "$CLAUDE_CONFIG_DIR/plugins/cache/koenrohrer/self-improve" && cp -R plugin "$CLAUDE_CONFIG_DIR/plugins/cache/koenrohrer/self-improve/0.2.2"
"""
SHIP = "import sys; sys.path.insert(0, 'dev'); import release; release.check = lambda: print('checked', open('plugin/x').read()) or True; release.ship('0.2.2: b', 'x <x@example.com>')"
with tempfile.TemporaryDirectory() as d:
    d = Path(d); repo = d / "r"; (repo / "plugin/.claude-plugin").mkdir(parents=True); (repo / "dev").mkdir(); (d / "claude").write_text(CLAUDE); (d / "claude").chmod(0o755)
    env = {**os.environ, "HOME": str(d), "PATH": f"{d}{os.pathsep}{os.environ['PATH']}", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": str(d / "gitconfig"), "PYTHONDONTWRITEBYTECODE": "1"}
    (d / "gitconfig").write_text("[user]\nname = x\nemail = x@example.com\n"); (repo / "dev/release.py").write_bytes((CI.parent / "release.py").read_bytes()); (repo / "dev/release_audit.py").write_text("print('newest release: 0.2.2 ok')")
    def git(*a): return subprocess.run(["git", *a], cwd=repo, env=env, capture_output=True, text=True, check=True).stdout.strip()
    def put(v, x): (repo / "plugin/.claude-plugin/plugin.json").write_text(json.dumps(dict(version=v))); (repo / "plugin/x").write_text(x)
    def ship(): q = subprocess.run([sys.executable, "-c", SHIP], cwd=repo, env=env, capture_output=True, text=True); return q.returncode, q.stdout + q.stderr, git("--git-dir", str(d / "o.git"), "log", "-1", "--format=%s", "main")
    git("init", "-q", "--bare", str(d / "o.git")); git("init", "-q"); git("checkout", "-q", "-b", "main"); git("remote", "add", "origin", str(d / "o.git"))
    put("0.2.1", "a"); git("add", "-A"); git("commit", "-qm", "0.2.1: a"); git("push", "-q", "origin", "main"); put("0.2.2", "broken"); git("commit", "-qam", "0.2.2: b"); put("0.2.2", "fixed")
    c, o, top = ship(); ok("ship: a correction that is not in the release commit stops it before the checks, and nothing is pushed", c == 1 and "STOPPED" in o and "--amend" in o and "checked" not in o and top == "0.2.1: a", (c, o, top))
    git("commit", "-qa", "--amend", "--no-edit"); c, o, top = ship(); ok("ship: once it is amended, what was checked is what is pushed", c == 0 and "checked fixed" in o and top == "0.2.2: b" and git("show", "origin/main:plugin/x") == "fixed", (c, o, top))
    git("push", "-qf", "origin", "HEAD~1:main"); git("reset", "-q", "--soft", "HEAD~1"); c, o, top = ship(); ok("ship: without a release commit it still makes one of the changed files", c == 0 and top == "0.2.2: b" and git("show", "origin/main:plugin/x") == "fixed", (c, o, top))

# check.py --changed in a made-up repo: a test_si of two sections, and seven other test files that say their name
with tempfile.TemporaryDirectory() as d:
    repo = Path(d); others = "import team track stale try meaning first_note config_dir".split(); env = {**{k: v for k, v in os.environ.items() if not k.startswith("CHECK_")}, "HOME": d, "GIT_CONFIG_NOSYSTEM": "1"}
    def put(f, text): (repo / f).parent.mkdir(parents=True, exist_ok=True); (repo / f).write_text(text)
    def git(*a): subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@example.com", "-c", "commit.gpgsign=false", *a], cwd=repo, env=env, capture_output=True, check=True)
    def changed(f, text="# 2\n"):
        put(f, text); q = subprocess.run([sys.executable, "-B", "dev/check.py", "--changed"], cwd=repo, env=env, capture_output=True, text=True); git("add", "-A"); git("commit", "-qm", "x"); return q.returncode, q.stdout + q.stderr
    put("dev/check.py", (CI.parent / "check.py").read_text()); put("dev/test_si.py", 'results = []\n# -- one\nresults.append(("a skill called alpha", True, ""))\n# -- two\nresults.append(("b", True, ""))\nbad = [r for r in results if not r[1]]\n')
    for x in others: put(f"dev/test_{x}.py", f"import os; os.write(1, b'ran {x}\\n')\n")      # in one piece: they run side by side
    put(".gitignore", "dev/.check.json\n"); put("dev/.check.json", json.dumps(dict(seconds={}, runs={"one": [], "two": []}))); git("init", "-q"); git("add", "-A"); git("commit", "-qm", "x")
    for f in ("dev/planted.py", "dev/planted/a.json", "dev/meaning/notes.json"):
        c, o = changed(f); ok(f"check.py --changed: a change to {f} runs the test files beside test_si", c == 0 and f"because of {f}" in o and all(f"ran {x}\n" in o for x in others), (c, o))
    c, o = changed("dev/test_track.py", "import os, sys; os.write(1, b'ran track\\n'); sys.exit(1)\n"); ok("check.py --changed: a test file that was changed and fails is run, and fails", c == 1 and "ran track" in o, (c, o)); changed("dev/test_track.py", "import os; os.write(1, b'ran track\\n')\n")
    c, o = changed("plugin/skills/alpha/SKILL.md"); ok("check.py --changed: a skill runs the section that names it, and then those files", c == 0 and "1/1 passed in 1 of" in o and "ran team" in o, (c, o))
    c, o = changed("README.md"); ok("check.py --changed: nothing is run for a file no check here reads, and it says so", c == 0 and "nothing: no change since the last commit to the plugin" in o and "ran" not in o, (c, o))

bad = [r for r in results if not r[1]]
for name, good, detail in bad: print("FAIL", name, "\n    ", detail[:900])
print(f"{len(results) - len(bad)}/{len(results)} passed"); sys.exit(1 if bad else 0)
