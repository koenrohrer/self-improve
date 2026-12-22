"""Experiment 103 (evals/analysis/experiments/100-199/E103-the-long-rules-cut-under-4500.md): the week-5 script on Claude
Haiku 5.5, once with the plugin as released (0.2.83; long rules of 4,703 characters) and twice with the long rules cut
to 4,496 characters (E103-variant.patch), nothing else changed.

Round names: e103-r (as released), e103-v1 and e103-v2 (the cut)."""
import types
from rounds import r23

PLUGINS = {"r": "/tmp/plugin-e103r", "v1": "/tmp/plugin-e103v", "v2": "/tmp/plugin-e103v"}


def for_round(rnd):
    _, arm = rnd.split("-")
    d = {k: v for k, v in vars(r23).items() if not k.startswith("_")}
    d.update(__doc__=__doc__, STEER="auto", MODEL="claude-haiku-5-5", PLUGIN_DIR=PLUGINS[arm])
    return types.SimpleNamespace(**d)
