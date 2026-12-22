"""Experiment 82 (evals/analysis/experiments/000-099/E82-the-hook-sets-the-date-second-attempt.md): experiment 81's arms r and w
again, nine sessions a model an arm. Arm r: the plugin as released (0.2.76). Arm w: E81-variant-w.patch, the hook sets
the date of the next notes check 30 days on at the request.

Round names: e82-<h|s|o>-<r|w>-<run>. Two turns, ask mode."""
import types
from rounds import e79

PLUGINS = {"r": "/tmp/plugin-e81r", "w": "/tmp/plugin-e81w"}


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    base = e79.for_round(f"e79-{model}-q-{run}")
    d = dict(vars(base)); d.update(__doc__=__doc__, PLUGIN_DIR=PLUGINS[arm])
    return types.SimpleNamespace(**d)
