"""Experiment 72 (evals/analysis/experiments/000-099/E72-a-topic-that-moved.md): experiment 71's repo and request, the plugin
as released against a variant whose save command says when it has moved a topic out of the loaded notes.

Round names: e72-<h|s|o>-<r|v>-<run>. Arm r: released (0.2.73). Arm v: E72-variant.patch. One turn, auto mode."""
import types
from simdef import S, T
from rounds import e71

PLUGINS = {"r": "/tmp/plugin-e69", "v": "/tmp/plugin-e72v"}


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    base = e71.for_round(f"e71-{model}-t-{run}")
    d = dict(vars(base)); d.update(__doc__=__doc__, PLUGIN_DIR=PLUGINS[arm], SESS=[S("w", 1, "billing-assistant", T(e71.ASK, tag="learn"))])
    return types.SimpleNamespace(**d)
