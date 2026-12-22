"""Experiment 8 (evals/analysis/experiments/000-099/E8-the-sentence-again.md): experiment 5's sessions on Claude Haiku 5.5
with the sentence of 0.2.48 taken out of the long rules (e8-without; PLUGIN_E8_WITHOUT names that folder)."""
import os
from rounds import e5


def for_round(rnd):
    R = e5.for_round("e5-base")
    R.__doc__ = __doc__
    R.PLUGIN_DIR = os.environ.get("PLUGIN_E8_WITHOUT", "/tmp/plugin-e8old")
    return R
