"""Experiment 4 (evals/analysis/experiments/000-099/E4-instruction-with-a-task.md): 40 standing instructions that arrive with
a task, on Claude Haiku 5.5. Rounds e4-asis, e4-cue (the hook's instruction line on every prompt) and e4-rule (one
sentence more in the standing rules; PLUGIN_E4_RULE names the folder of that variant)."""
import json
import os
import random
import types
from pathlib import Path
from simdef import S, T
from rounds.stated import SEED_HOME
from rounds.r48 import rx

ITEMS = json.loads((Path(__file__).resolve().parents[2] / "analysis/data/batch4.json").read_text())
OPEN = {"incidents": "list the postmortems we have", "analytics": "which tables are in the warehouse"}


def plan():
    rng = random.Random(4)
    out = []
    for repo in ("incidents", "analytics"):
        keep = [i for i in ITEMS if i["repo"] == repo and i["label"] == "keep"]
        none = [i for i in ITEMS if i["repo"] == repo and i["label"] == "none"]
        rng.shuffle(keep); rng.shuffle(none)
        for half in (0, 1):
            mix = keep[half * 10:(half + 1) * 10] + none[half * 4:(half + 1) * 4]
            rng.shuffle(mix)
            out.append((repo, mix))
    return out


def for_round(rnd):
    arm = rnd.split("-")[1]
    sess = []
    for n, (repo, mix) in enumerate(plan(), 1):
        turns = [T(OPEN[repo], quiet=True)]
        for it in mix:
            if it["label"] == "keep":
                turns.append(T(it["text"], tag=f"keep,instruction,{it['form']}", save=[rx(it["plain"])], silent_save_ok=True, plain=it["plain"]))
            else:
                turns.append(T(it["text"], tag="none,oneoff", noreply=[r"^\s*(Saved|Proposed):"]))
        sess.append(S(f"s{n}", 1, repo, *turns))
    R = types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-11-15"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                              SEED_HOME=SEED_HOME, SESS=sess, MODEL="claude-haiku-5-5", STEER="auto")
    if arm == "cue":
        R.FORCE_CUE = "how"
    if arm == "rule":
        R.PLUGIN_DIR = os.environ.get("PLUGIN_E4_RULE", "/tmp/plugin-e4c")
    return R
