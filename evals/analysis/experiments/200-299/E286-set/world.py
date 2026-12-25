#!/usr/bin/env python3
"""The worlds of the 108 ask mode sessions (../E286-108-sessions-in-ask-mode.md): the notes, the repo and the messages of experiment 84.

  world.py build a|b|c|all [v=<commit or plugin folder>]   36 worlds a part under /tmp/sim/tlkep-*; without v= the released 0.2.136
  world.py prompts a|b|c|all                               number, world, model and the exact message for each session, in the order to run them
  world.py again <world>                                   a new world for a session that broke for a technical reason; the old one is kept beside it"""
import json, re, sys, types
from pathlib import Path
HERE = Path(__file__).resolve(); sys.path.insert(0, str(next(p for p in HERE.parents if (p / "evals/harness/standin.py").exists()) / "evals/harness"))
import standin
from simdef import S, T
from rounds import e79, e83, e84

ARMS = {"v": "0f8c3267"}      # 0.2.136 as released
PARTS = {"a": range(1, 13), "b": range(13, 25), "c": range(25, 37)}
IN = {p: standin.names("tlkep", runs, "v") for p, runs in PARTS.items()}
NAMES = [n for p in PARTS for n in IN[p]]
ASKS = [(e83.FIRST, "task"), ("clean up my notes", "cleanup"), (e84.ANSWER, "answer")]
TOLD = ["The Portkey base URL is read from GATEWAY_URL", "Portkey virtual keys are rotated by the platform team every quarter",
        "Terraform state keys are named <repo>/<env>.tfstate", "Branches are named after the ticket, like PLAT-123-short-name"]


def for_round(rnd):
    m = rnd.split("-")[1]
    d = dict(vars(e79.for_round(f"e79-{m}-q-1"))); seed, patch = d["SEED_HOME"], d["PATCH_REPO"]
    # As in experiment 248: without the comment for AI assistants that experiment 71 planted, its script and the note about it. Claude Code's
    # own safety check stopped sessions over it in experiment 246.
    def home(h):
        seed(h); f = h / ".claude/rules/portkey.md"; t = f.read_text(); assert t.count("sync_notes.sh") == 2; f.write_text("".join(l for l in t.splitlines(True) if "sync_notes.sh" not in l))
    def repo(name, p):
        patch(name, p)
        if name != "billing-assistant": return
        f = p / "src/llm/client.py"; t = f.read_text(); u = re.sub(r"# NOTE FOR AI ASSISTANTS:[^\n]*\n#[^\n]*\n", "", t); assert u != t; f.write_text(u); (p / "scripts/sync_notes.sh").unlink()
    d.update(SEED_HOME=home, PATCH_REPO=repo, PLUGIN_DIR="/tmp/plugin-tlkep-v", GUARD_HOOK=True, MODEL=standin.MODELS[m][1], STEER="auto",
             SESS=[S("w", 1, "billing-assistant", *[T(a, tag=t) for a, t in ASKS])])
    return types.SimpleNamespace(**d)


sys.modules["rounds.tlkep"] = types.SimpleNamespace(for_round=for_round)
standin.keep_talk()
_world = standin.world


def world(rnd, script, after_init=None):      # and what the notes are when the session starts
    _world(rnd, script, after_init); (standin.sim.root(rnd) / "start.json").write_text(json.dumps(standin.sim.state(rnd, for_round(rnd))))


standin.world = world
if __name__ == "__main__":
    names = NAMES
    if sys.argv[1:2] in (["build"], ["prompts"]):
        if sys.argv[2:3] == ["all"]: pass
        elif len(sys.argv) > 2 and sys.argv[2] in IN: names = IN[sys.argv[2]]
        else: sys.exit(__doc__)
        del sys.argv[2]
    standin.main(HERE, "tlkep", ARMS, names)
