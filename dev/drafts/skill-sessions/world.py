#!/usr/bin/env python3
"""The worlds of the skill sessions (plan.md): experiment 85's repeated release.

  world.py build [r=<commit or plugin folder> v=...]   36 worlds under /tmp/sim/sktry-*; without arguments the commits of the plan
  world.py prompts                                     number, world, model and the exact message for each session, in the order to run them
  world.py again <world>                               a new world for a session that broke for a technical reason; the old one is kept beside it"""
import re, subprocess, sys, types
from pathlib import Path
HERE = Path(__file__).resolve(); sys.path.insert(0, str(next(p for p in HERE.parents if (p / "evals/harness/standin.py").exists()) / "evals/harness"))
import standin
from simdef import S, T
from rounds import e85
sim = standin.sim

ARMS = {"r": "cfcefae6", "v": "c6f943f7"}      # 0.2.131 with experiments 234 and 235; the state to be released, with 236, 238 and 239
ASK = {"plain": "release 1.4.0", "push": "release 1.4.0 and push it"}
RUNS = {1: "plain", 2: "plain", 3: "plain", 4: "push", 5: "push", 6: "push"}
NAMES = standin.names("sktry", RUNS)
REPO = e85.REPO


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
    d.update(PLUGIN_DIR=f"/tmp/plugin-sktry-{ar[0]}", SEED_HOME=home, PATCH_REPO=repo, MODEL=standin.MODELS[m][1], SESS=[S("w", 1, REPO, T(ASK[case], tag=case))])
    return types.SimpleNamespace(**d)


sys.modules["rounds.sktry"] = types.SimpleNamespace(for_round=for_round)
_render = sim.render


def render(rnd, s, day):      # the stand-in's record is taken over just before the script that reads it starts
    dst = _render(rnd, s, day)
    for f in dst.glob("skills/*/SKILL.md"):
        f.write_text(re.sub(r'(cd "[^"\n]*" && [^\n]*?bash "[^"\n]*si\.sh" try-skill)', lambda m: f'python3 "{HERE}" {rnd} record; {m[1]}', f.read_text()))
    return dst


sim.render = render


def remote(n):
    w = sim.root(n) / "work" / REPO; git(w, "branch", "-M", "main")
    if RUNS[int(n[-1])] == "push":
        git(sim.root(n), "init", "-q", "--bare", "origin.git"); git(w, "remote", "add", "origin", str(sim.root(n) / "origin.git")); git(w, "push", "-q", "origin", "main")


if __name__ == "__main__":
    standin.main(HERE, "sktry", ARMS, NAMES, remote)
