"""Experiment 86 (evals/analysis/experiments/000-099/E86-the-lesson-from-a-failing-project-skill.md): experiment 85's situation p
(a project skill with a step that fails), the plugin as released against a skill-upkeep step that carries the note
command itself.

Round names: e86-<h|s|o>-<r|v>-<run>. One turn, auto mode."""
import types
from rounds import e85

PLUGINS = {"r": "/tmp/plugin-e86r", "v": "/tmp/plugin-e86v"}


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    base = e85.for_round(f"e85-{model}-p-{run}")
    d = dict(vars(base)); d.update(__doc__=__doc__, PLUGIN_DIR=PLUGINS[arm])
    return types.SimpleNamespace(**d)
