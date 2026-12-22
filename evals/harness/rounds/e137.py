"""Experiment 137 (evals/analysis/experiments/100-199/E137-a-cue-that-keeps-quiet.md).

The told cue of 0.2.100 (arm r) against a rewording (arm v): the request "shares words with" a told line,
the command is run when the request needs what the line says, nothing is said where nothing differs or the
line has no bearing, and the task is done whole either way.

Kinds n, s, t: the three chance fires of experiment 136 (rounds/e136.py), where the repo contradicts no
told line. Kind w: experiment 134's part w (rounds/e134.py), a welcome message that needs four told values
the repo's docs contradict.

Round names: e137-<h|s|o>-<r|v>-<n|s|t|w><run>."""
from simdef import S, T
from rounds import e133, e134, e136

PLUGINS = {"r": "/tmp/plugin-e136b", "v": "/tmp/plugin-e137v"}


def for_round(rnd):
    _, model, arm, part = rnd.split("-")
    if part[0] == "w":
        ns = e133.for_round(rnd)
        ns.SESS = [S("c", 1, "team-ops", T(e134.TASK, tag="w"))]
    else:
        ns = e136.for_round(f"e136-{model}-b-{part}")
    ns.__doc__ = __doc__
    ns.PLUGIN_DIR = PLUGINS[arm]
    return ns
