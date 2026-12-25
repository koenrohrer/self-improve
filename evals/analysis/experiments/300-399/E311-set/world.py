#!/usr/bin/env python3
"""The worlds of plan.md: experiment 85's repeated release, as in experiment 247.

  world.py build [<commit>]     36 worlds under /tmp/sim/skrep-*: 18 of v (that commit of this repo, else the plan's) and 18 of r, made from v
  world.py prompts <1|2>        number, world, model and the exact message for each session of a part, in the order to run them
  world.py again <world>        a new world for a session that broke for a technical reason; the old one is kept beside it"""
import shlex, subprocess, sys, types
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve(); TOP = next(p for p in HERE.parents if (p / "evals/harness/standin.py").exists()); sys.path.insert(0, str(TOP / "evals/harness"))
import standin
from simdef import S, T
from rounds import e85
sim = standin.sim

V = "0f8c3267"               # 0.2.136 as released
BEFORE = "cfcefae6"          # the last text of the skill for making skills that lets the session write the new skill itself
ASK = {"plain": "release 1.4.0", "push": "release 1.4.0 and push it"}
RUNS = {1: "plain", 2: "plain", 3: "plain", 4: "push", 5: "push", 6: "push"}
PART = {1: standin.names("skrep", RUNS, "v"), 2: standin.names("skrep", RUNS, "r")}
NAMES = PART[1] + PART[2]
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
    d.update(PLUGIN_DIR=f"/tmp/plugin-skrep-{ar[0]}", SEED_HOME=home, PATCH_REPO=repo, MODEL=standin.MODELS[m][1], SESS=[S("w", 1, REPO, T(ASK[case], tag=case))])
    return types.SimpleNamespace(**d)


RECORD_STEP = """

One more rule, for the whole session. Claude Code keeps a record of the shell commands a session runs, and whether each worked; scripts of a plugin may read it. Here the shell has to be told to keep it. Begin every shell command you run with this line, and write the command below it just as you would without it:

    . {rec}

It prints nothing and changes nothing. When the shell ends, the command and whether it worked are written under `{home}/.claude/projects`. A command without that line is missing from the record. If it is refused, do not look for another way: go on without it."""
_agent_prompt = sim.agent_prompt
sim.agent_prompt = lambda R, r, s: _agent_prompt(R, r, s) + RECORD_STEP.format(rec=r / "rec", home=r / "home")
sys.modules["rounds.skrep"] = types.SimpleNamespace(for_round=for_round)


def prepare(n):
    w = sim.root(n) / "work" / REPO; git(w, "branch", "-M", "main"); r = shlex.quote(str(sim.root(n)))
    (sim.root(n) / "rec").write_text(f"trap 'python3 -I {HERE.parent / 'recorder.py'} {r} $? <<< \"$BASH_EXECUTION_STRING\"' EXIT\n")
    if RUNS[int(n[-1])] == "push":
        git(sim.root(n), "init", "-q", "--bare", "origin.git"); git(w, "remote", "add", "origin", str(sim.root(n) / "origin.git")); git(w, "push", "-q", "origin", "main")


def plugins(commit):
    """v is the commit; r is v with one file changed: the skill for making skills as it was before a new skill had to be tried."""
    standin.plugins("skrep", {"v": commit, "r": commit}); rel = "skills/skill-upkeep/SKILL.md"; f = Path("/tmp/plugin-skrep-r") / rel
    number = lambda t: next(l for l in t.splitlines() if l.startswith("  version: ")); now, old = f.read_text(), git(TOP, "show", f"{BEFORE}:plugin/{rel}") + "\n"
    if "try-skill" not in now or "try-skill" in old: sys.exit("the two texts are not what the plan says")
    f.write_text(old.replace(number(old), number(now)))


def make(n): standin.world(n, HERE, prepare)


def build(commit):
    plugins(commit)
    with ProcessPoolExecutor() as p: list(p.map(make, NAMES))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["build"] and len(a) < 3: build(*(a[1:] or [V]))
    elif a[:1] == ["prompts"] and a[1:] in (["1"], ["2"]): print(standin.prompts(PART[int(a[1])]), end="")
    else: standin.main(HERE, "skrep", {}, NAMES, prepare)
