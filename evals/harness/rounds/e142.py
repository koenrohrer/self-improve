"""Experiment 142 (evals/analysis/experiments/100-199/E142-a-note-shown-as-it-stands-second-attempt.md).

The second attempt at experiment 141, declared as one: the same profile and requests, the released plugin
(0.2.101) beside the notes-show text with experiment 141's first paragraph and a reworded second sentence.

Round names: e142-<h|s|o>-<r|v>-<f|t><run>. r = released, v = variant. One session, one turn."""
from rounds import e140

PLUGINS = {"r": "/tmp/plugin-e139r", "v": "/tmp/plugin-e142v"}


def for_round(rnd):
    _, model, arm, kr = rnd.split("-")
    ns = e140.for_round(f"e140-{model}-{kr[0]}-{kr[1:]}")
    ns.PLUGIN_DIR = PLUGINS[arm]
    ns.__doc__ = __doc__
    return ns
