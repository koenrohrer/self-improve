"""Experiment 138 (evals/analysis/experiments/100-199/E138-a-cue-that-keeps-quiet-second-attempt.md).

The second attempt at experiment 137. The told cue of 0.2.100 (arm r) against a second rewording (arm v):
as experiment 137's, with the sentence about lines Claude found itself made plain and placed before the
sentence about saying nothing, and without the sentence about doing the whole task. Arm a is the plugin
before the cue (0.2.99), run only on the restore request with Haiku.

Kinds n, s, t: the three chance fires of experiment 136 (rounds/e136.py). Kind w: experiment 134's part w
(rounds/e134.py).

Round names: e138-<h|s|o>-<a|r|v>-<n|s|t|w><run>."""
from simdef import S, T
from rounds import e133, e134, e136

PLUGINS = {"a": "/tmp/plugin-e134r", "r": "/tmp/plugin-e136b", "v": "/tmp/plugin-e138v"}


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
