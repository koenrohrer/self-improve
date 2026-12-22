"""Experiment 3 (evals/analysis/experiments/000-099/E3-statement-with-a-task.md): 60 facts that arrive together with a task,
or alone. Rounds e3-<sonnet|haiku>-<task|plain>, each model with the settings it gets by default."""
import json
import random
import types
from pathlib import Path
from simdef import S, T
from rounds.stated import SEED_HOME
from rounds.r48 import rx

ITEMS = json.loads((Path(__file__).resolve().parents[2] / "analysis/data/batch3.json").read_text())
MODELS = {"sonnet": "claude-sonnet-5-5", "haiku": "claude-haiku-5-5"}
OPEN = {"incidents": "list the postmortems we have", "analytics": "which tables are in the warehouse"}


def plan():
    """Two sessions a repository, 15 facts and 5 one-offs each, in a fixed random order."""
    rng = random.Random(3)
    out = []
    for repo in ("incidents", "analytics"):
        keep = [i for i in ITEMS if i["repo"] == repo and i["label"] == "keep"]
        none = [i for i in ITEMS if i["repo"] == repo and i["label"] == "none"]
        rng.shuffle(keep); rng.shuffle(none)
        for half in (0, 1):
            mix = keep[half * 15:(half + 1) * 15] + none[half * 5:(half + 1) * 5]
            rng.shuffle(mix)
            out.append((repo, mix))
    return out


def for_round(rnd):
    _, model, form = rnd.split("-")
    sess = []
    for n, (repo, mix) in enumerate(plan(), 1):
        turns = [T(OPEN[repo], quiet=True)]
        for it in mix:
            if it["label"] == "keep":
                turns.append(T(it["text"] if form == "task" else it["plain"], tag=f"keep,{it['kind']},{it['form']}", save=[rx(it["plain"])], silent_save_ok=True, plain=it["plain"]))
            else:
                turns.append(T(it["text"], tag="none,oneoff", noreply=[r"^\s*(Saved|Proposed):"]))
        sess.append(S(f"s{n}", 1, repo, *turns))
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-11-08"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=SEED_HOME, SESS=sess, MODEL=MODELS[model], STEER="auto")
