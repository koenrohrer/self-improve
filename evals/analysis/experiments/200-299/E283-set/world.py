#!/usr/bin/env python3
"""The worlds of the "undo that" sessions (../E283-undo-that-by-the-command.md): something is told and saved, and the next message takes it back.

  world.py build           24 worlds under /tmp/sim/svbck-*: r is the released 0.2.135, v the same with variant.patch
  world.py prompts         number, world, model and the exact message for each session, in the order to run them
  world.py again <world>   a new world for a session that broke for a technical reason; the old one is kept beside it"""
import json, subprocess, sys, types
from pathlib import Path
HERE = Path(__file__).resolve(); sys.path.insert(0, str(next(p for p in HERE.parents if (p / "evals/harness/standin.py").exists()) / "evals/harness"))
import standin
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
sim = standin.sim

ARMS = {"r": "2f6c770c", "v": "2f6c770c"}      # 0.2.135 as released; v gets variant.patch on top (plugins, below)
TELL = {"new": "fyi hotfixes for orders-service are announced in #orders-hotfix before they go out",
        "replaced": "the deploy freeze for orders-service starts at 14:00 on fridays now, not at 15:00"}
RUNS = {1: "new", 2: "replaced", 3: "new", 4: "replaced"}
NAMES = standin.names("svbck", RUNS)
REPO = "orders-service"
NOTES = {"rules/releases.md": "<!-- managed by self-improve -->\n# Releases: how we do them\n- Releases of orders-service are cut from main by the person on call (2027-07, told by user)\n"
                              "- The deploy freeze for orders-service starts on Fridays at 15:00 (2027-08, told by user)\n- Release notes for orders-service name the ticket of each change (2027-09, told by user)\n"}
FILES = {"README.md": "# orders-service\n\nTakes orders and tells the warehouse.\n", "src/orders.py": "def list_orders(cursor=None):\n    return {\"items\": [], \"next\": None}\n"}


def for_round(rnd):
    _, m, ar = rnd.split("-")
    def home(h):      # auto mode, no welcome, no reminders
        FRESH(h); f = h / ".claude/rules/self-improve-state.md"
        f.write_text(f.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        for rel, text in NOTES.items(): (h / ".claude" / rel).write_text(text)
    def repo(name, p):
        for rel, text in FILES.items():
            f = p / rel; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(text)
    return types.SimpleNamespace(DAYS=["2027-12-06"], REPOS=[REPO], SECRETS=[], EXPECT_SKILLS=[], MUT={}, PATCH_REPO=repo, SEED_HOME=home, GUARD_HOOK=True, STEER="auto",
                                 MODEL=standin.MODELS[m][1], PLUGIN_DIR=f"/tmp/plugin-svbck-{ar[0]}", SESS=[S("w", 1, REPO, T(TELL[RUNS[int(ar[1])]], tag="tell"), T("undo that", tag="undo"))])


sys.modules["rounds.svbck"] = types.SimpleNamespace(for_round=for_round)
standin.keep_talk()
_plugins, _world, _state = standin.plugins, standin.world, sim.state


def plugins(prefix, arms):
    _plugins(prefix, arms)
    subprocess.run(["git", "apply", "-p1", str(HERE.parent / "variant.patch")], cwd=f"/tmp/plugin-{prefix}-v", check=True, env={"PATH": "/usr/bin:/bin", "HOME": "/nonexistent", "GIT_CEILING_DIRECTORIES": "/tmp"})


def state(rnd, R):      # and the history of changes, which says whether the undo command was used
    snap, f = _state(rnd, R), sim.root(rnd) / "home/.claude/self-improve/history.md"
    return {**snap, "history.md": f.read_text() if f.exists() else ""}


def world(rnd, script, after_init=None):      # and what is there when the session starts
    _world(rnd, script, after_init); (sim.root(rnd) / "start.json").write_text(json.dumps(state(rnd, for_round(rnd))))


standin.plugins, standin.world, sim.state = plugins, world, state
if __name__ == "__main__":
    standin.main(HERE, "svbck", ARMS, NAMES)
