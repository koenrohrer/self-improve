"""Experiment 6 (evals/analysis/experiments/000-099/E6-the-sentence-on-sonnet.md): experiment 5's instructions on Claude
Sonnet 5.5, with the sentence added in 0.2.48 (e6-with) and without it (e6-without; PLUGIN_E6_WITHOUT names that
variant's folder)."""
import os
from rounds import e5


def for_round(rnd):
    R = e5.for_round("e5-base")
    R.__doc__ = __doc__
    R.MODEL = "claude-sonnet-5-5"
    R.DAYS = ["2027-11-29"]
    if rnd.split("-")[1] == "without":
        R.PLUGIN_DIR = os.environ.get("PLUGIN_E6_WITHOUT", "/tmp/plugin-e6old")
    return R
