"""Experiment 5 (evals/analysis/experiments/000-099/E5-line-and-offer.md): 40 fresh instructions that arrive with a task, on
Claude Haiku 5.5 with plugin 0.2.48. Rounds e5-base, e5-line (the hook's ordinary line names the case) and e5-offer
(one more sentence in the rules). PLUGIN_E5_LINE and PLUGIN_E5_OFFER name the folders of the two variants."""
import json
import os
import random
import types
from pathlib import Path
from simdef import S, T
from rounds.stated import SEED_HOME
from rounds.r48 import rx

ITEMS = json.loads((Path(__file__).resolve().parents[2] / "analysis/data/batch5.json").read_text())
OPEN = {"incidents": "list the postmortems we have", "analytics": "which tables are in the warehouse"}
VARIANT = {"line": os.environ.get("PLUGIN_E5_LINE", "/tmp/plugin-e5b"), "offer": os.environ.get("PLUGIN_E5_OFFER", "/tmp/plugin-e5c")}


def plan():
    rng = random.Random(5)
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
                turns.append(T(it["text"], tag="none,oneoff"))
        sess.append(S(f"s{n}", 1, repo, *turns))
    R = types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-11-22"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                              SEED_HOME=SEED_HOME, SESS=sess, MODEL="claude-haiku-5-5", STEER="auto")
    if arm in VARIANT:
        R.PLUGIN_DIR = VARIANT[arm]
    return R
