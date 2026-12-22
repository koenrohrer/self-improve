"""Experiment 183 (evals/analysis/experiments/100-199/E183-an-undo-after-the-look-back-saves.md): the undo the weekly look back
offers since 0.2.111, actually given. Experiment 182's week on the released plugin (0.2.111): on the day the look back
is due, a task, then "undo 2" or "undo all". One day only.

Round names: e183-<h|s|o>-<2|a><run>."""
import types
from simdef import S, T
from rounds import e173, e182

PLUGIN = "/tmp/plugin-e183"            # git archive of main's plugin/ at 0.2.111, byte for byte
TURN2 = {"2": "undo 2", "a": "undo all"}


def for_round(rnd):
    _, model, kr = rnd.split("-")
    base = e182.for_round(f"e182-{model}-vw1")
    d = S("D", 1, e173.REPO, T(e173.TASK1, tag="task"), T(TURN2[kr[0]], tag="undo"))
    return types.SimpleNamespace(__doc__=__doc__, DAYS=base.DAYS, REPOS=base.REPOS, SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 PATCH_REPO=base.PATCH_REPO, GUARD_HOOK=True, TRACK_REPO=True, SEED_HOME=base.SEED_HOME, SESS=[d],
                                 MODEL=base.MODEL, STEER="auto", PLUGIN_DIR=PLUGIN)
