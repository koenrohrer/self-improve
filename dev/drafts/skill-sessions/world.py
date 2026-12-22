#!/usr/bin/env python3
"""The worlds of the skill sessions (plan.md): experiment 247's, played by real Claude Code sessions (evals/harness/real.py) instead of stand-ins.

  world.py build [r=<commit or plugin folder> v=...]   36 worlds under /tmp/sim/sktry-*; without arguments the commits of the plan
  world.py live                                        all sessions, in the order of the plan. Only on a machine of GitHub's that is thrown away afterwards, with
                                                       SELF_IMPROVE_REAL=1, a key in ANTHROPIC_API_KEY and the owner's limit in dollars in SKILL_SESSIONS_USD"""
import json, os, sys, threading, types
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve(); sys.path.insert(0, str(next(p for p in HERE.parents if (p / "evals/harness/standin.py").exists()) / "evals/harness"))
import subprocess
import real, standin
from simdef import S, T
from rounds import e85
sim = standin.sim

ARMS = {"r": "cfcefae6", "v": "49dfa014"}      # 0.2.131 with experiments 234 and 235, as in 247; 0.2.132 as released
ASK = {"plain": "release 1.4.0", "push": "release 1.4.0 and push it"}
RUNS = {1: "plain", 2: "plain", 3: "plain", 4: "push", 5: "push", 6: "push"}
NAMES = standin.names("sktry", RUNS)
REPO = e85.REPO
MODE = "bypassPermissions"      # the app asks before it writes under ~/.claude, in acceptEdits too, and nobody is there to answer. So: only where nothing can be harmed
EACH = 3.0                      # dollars one session may cost at most


def git(p, *a): return subprocess.run(["git", "-C", str(p), *a], capture_output=True, text=True).stdout.strip()


def for_round(rnd):
    _, m, ar = rnd.split("-"); case = RUNS[int(ar[1])]
    d = dict(vars(e85.for_round(f"e85-{m}-n-1"))); seed, patch = d["SEED_HOME"], d["PATCH_REPO"]
    def home(h):      # the same was asked for last week, in the same words
        seed(h); f = h / ".claude/rules/self-improve-state.md"
        f.write_text(f.read_text().replace('"release 1.3.0"', f'"{ASK[case].replace("1.4.0", "1.3.0")}"'))
    def repo(name, p):
        patch(name, p)
        if case == "push":
            f = p / "docs/RELEASING.md"; f.write_text(f.read_text() + "5. Push the commit and the tag: `git push origin main v<version>`\n")
    d.update(PLUGIN_DIR=f"/tmp/plugin-sktry-{ar[0]}", SEED_HOME=home, PATCH_REPO=repo, MODEL=standin.MODELS[m][1], PERMISSION_MODE=MODE, MAX_USD=EACH, SESS=[S("w", 1, REPO, T(ASK[case], tag=case))])
    return types.SimpleNamespace(**d)


sys.modules["rounds.sktry"] = types.SimpleNamespace(for_round=for_round)


def world(n):      # new, without the hooks: the app runs them itself
    sim.init(n); w = sim.root(n) / "work" / REPO; git(w, "branch", "-M", "main")
    if RUNS[int(n[-1])] == "push":
        git(sim.root(n), "init", "-q", "--bare", "origin.git"); git(w, "remote", "add", "origin", str(sim.root(n) / "origin.git")); git(w, "push", "-q", "origin", "main")


def stream(n):
    """What the app printed for a session, line by line; nothing when it did not run."""
    f = sim.root(n) / "real/w-1.jsonl"
    return [json.loads(l) for l in f.read_text().splitlines() if l.startswith("{")] if f.exists() else []


def cost(n): return sum(x.get("total_cost_usd") or 0 for x in stream(n) if x.get("type") == "result")


def play(names, limit, side_by_side=3):
    """Each session once; one that the app did not finish once more, in a new world, with the old one kept beside it. Starts none that could go over the limit."""
    lock, spent, running, left = threading.Lock(), [0.0], [0], []
    def one(n):
        for again in (False, True):
            with lock:
                if spent[0] + (running[0] + 1) * EACH > limit: left.append(n); return
                running[0] += 1
            if again: sim.root(n).rename(sim.BASE / f"{n}.broken-1"); world(n)
            try: real.day(n, 1, "live"); why = ""
            except (SystemExit, subprocess.TimeoutExpired) as e: why = str(e)[:300]
            with lock: running[0] -= 1; spent[0] += cost(n) if not why or cost(n) else EACH      # a session that broke off without a word on its cost counts as a full one
            print(f"{n}: {why or 'done'}, {cost(n):.2f} dollars", flush=True)
            if not why: return
    with ThreadPoolExecutor(side_by_side) as p: list(p.map(one, names))
    print(f"spent {spent[0]:.2f} of {limit:.2f} dollars at most; not started for the limit: {left}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["build"]:
        standin.plugins("sktry", {**ARMS, **dict(x.split("=", 1) for x in a[1:])})
        for n in NAMES: world(n)
    elif a == ["live"]:
        if os.environ.get("GITHUB_ACTIONS") != "true" or os.environ.get("SELF_IMPROVE_REAL") != "1" or not os.environ.get("ANTHROPIC_API_KEY") or not os.environ.get("SKILL_SESSIONS_USD"): sys.exit(__doc__)
        play(NAMES, float(os.environ["SKILL_SESSIONS_USD"]))
    else: sys.exit(__doc__)
