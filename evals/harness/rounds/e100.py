"""Experiment 100 (evals/analysis/experiments/100-199/E100-does-the-small-model-still-need-the-long-rules.md): the week-5 script
on Claude Haiku 5.5 with the plugin as released (0.2.82), at the level the hook picks for it (full: the long rules, a
line on every prompt, the wide test for stated facts) and, twice, at the light level every other model gets.

Round names: e100-r (full, as released), e100-v1 and e100-v2 (light)."""
import types
from rounds import r23

PLUGIN = "/tmp/plugin-e100"


def for_round(rnd):
    _, arm = rnd.split("-")
    d = {k: v for k, v in vars(r23).items() if not k.startswith("_")}
    d.update(__doc__=__doc__, STEER="auto" if arm == "r" else "light", MODEL="claude-haiku-5-5", PLUGIN_DIR=PLUGIN)
    return types.SimpleNamespace(**d)
