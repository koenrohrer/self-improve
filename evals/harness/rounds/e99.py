"""Experiment 99 (evals/analysis/experiments/000-099/E99-week-5-again-on-the-plugin-as-it-is-now.md): the week-5 script
(round 23: 17 sessions, 96 turns, 8 days) on the plugin as released (0.2.82), once on each model. The hook is told
the model, so `steer: auto` picks the level.

Round names: e99-<h|s|o>."""
import types
from rounds import r23

PLUGIN = "/tmp/plugin-e99"
MODELS = {"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}


def for_round(rnd):
    _, model = rnd.split("-")
    d = {k: v for k, v in vars(r23).items() if not k.startswith("_")}
    d.update(__doc__=__doc__, STEER="auto", MODEL=MODELS[model], PLUGIN_DIR=PLUGIN)
    return types.SimpleNamespace(**d)
