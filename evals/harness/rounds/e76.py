"""Experiment 76 (evals/analysis/experiments/000-099/E76-a-told-line-the-code-contradicts.md): experiment 75's profile and
request, the plugin as released against a variant with two changes: the cleanup skill reads told lines against the
repo, and the hook does not add the notes-check reminder to the request that is the notes check.

Round names: e76-<h|s|o>-<r|v>-<run>. Arm r: released (0.2.74). Arm v: E76-variant.patch. One turn, auto mode."""
import types
from rounds import e75

PLUGINS = {"r": "/tmp/plugin-e75", "v": "/tmp/plugin-e76v"}


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    base = e75.for_round(f"e75-{model}-c-{run}")
    d = dict(vars(base)); d.update(__doc__=__doc__, PLUGIN_DIR=PLUGINS[arm])
    return types.SimpleNamespace(**d)
