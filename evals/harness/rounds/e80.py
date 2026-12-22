"""Experiment 80 (evals/analysis/experiments/000-099/E80-the-date-of-the-next-notes-check.md): experiment 79's ask-mode notes
check, the plugin as released against a variant: the hook moves the date silently on the request that is the notes
check, and the skill sets the next date with a command.

Round names: e80-<h|s|o>-<r|v>-<run>. Arm r: released (0.2.75). Arm v: E80-variant.patch. Two turns, ask mode."""
import types
from rounds import e79

PLUGINS = {"r": "/tmp/plugin-e77", "v": "/tmp/plugin-e80v"}


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    base = e79.for_round(f"e79-{model}-q-{run}")
    d = dict(vars(base)); d.update(__doc__=__doc__, PLUGIN_DIR=PLUGINS[arm])
    return types.SimpleNamespace(**d)
