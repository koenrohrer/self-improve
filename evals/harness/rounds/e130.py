"""Experiment 130 (evals/analysis/experiments/100-199/E130-the-looking-done-by-the-helper-second-attempt.md).

The second attempt at experiment 129, declared as one: the same variant (E129-variant.patch), the same
material (rounds/e129.py), new sessions. What differs is the wording of one guard, fixed before the run.

Round names: e130-<h|s|o>-<r|v>-<run>, r = released (0.2.97), v = variant."""
from rounds import e129

NOTES, ASK, PLUGINS = e129.NOTES, e129.ASK, e129.PLUGINS


def for_round(rnd):
    ns = e129.for_round(rnd)
    ns.__doc__ = __doc__
    return ns
