"""Experiment 70 (evals/analysis/experiments/000-099/E70-fable-as-the-session-model.md): the plain-statements round (rounds/stated.py)
with Claude Fable 5.2 as the session's model. Round names: e70-f-<run>. The plugin as released (0.2.73), auto mode."""
import types
from rounds.stated import build


def for_round(rnd):
    d = build("claude-fable-5-2")
    return types.SimpleNamespace(__doc__=__doc__, STEER="auto", PLUGIN_DIR="/tmp/plugin-e69", **d)
