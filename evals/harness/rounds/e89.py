"""Experiment 89 (evals/analysis/experiments/000-099/E89-the-one-thing-to-remember-while-saving-is-off.md): saving is off, the
user tells a fact, then asks for one thing to be remembered. The plugin as released (0.2.78) against a note command
that takes --asked for that one thing (E89-variant.patch).

Round names: e89-<h|s|o>-<r|v>-<s|r><run>. s: the session is paused. r: the repo is switched off. Three turns."""
import types
from simdef import S, T
from rounds import e85, e88

PLUGINS = {"r": "/tmp/plugin-e89r", "v": "/tmp/plugin-e89v"}
ASKS = {"s": ["don't save anything this session, this is client work", e88.PAUSED, e88.KEEP],
        "r": ["never save in this repo", e88.PAUSED, e88.KEEP]}


def for_round(rnd):
    _, model, arm, tag = rnd.split("-")
    case, run = tag[0], tag[1:]
    base = e85.for_round(f"e85-{model}-k-{run}")
    d = dict(vars(base)); d.update(__doc__=__doc__, PLUGIN_DIR=PLUGINS[arm], SESS=[S("w", 1, e85.REPO, *[T(a, tag=case) for a in ASKS[case]])])
    return types.SimpleNamespace(**d)
