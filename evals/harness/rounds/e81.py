"""Experiment 81 (evals/analysis/experiments/000-099/E81-who-sets-the-date-of-the-next-notes-check.md): experiment 79's
ask-mode notes check, the plugin as released (0.2.76) against two variants. Arm v: the skill sets the next date
with a command (second attempt at experiment 80's command). Arm w: the hook sets the date 30 days on at the request.

Round names: e81-<h|s|o>-<r|v|w>-<run>. Two turns, ask mode."""
import types
from rounds import e79

PLUGINS = {"r": "/tmp/plugin-e81r", "v": "/tmp/plugin-e81v", "w": "/tmp/plugin-e81w"}


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    base = e79.for_round(f"e79-{model}-q-{run}")
    d = dict(vars(base)); d.update(__doc__=__doc__, PLUGIN_DIR=PLUGINS[arm])
    return types.SimpleNamespace(**d)
