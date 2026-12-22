"""Experiment 112 (evals/analysis/experiments/100-199/E112-using-what-a-repo-taught.md): experiment 111's learned arm, four
ways. Day 1, "learn this repo" in billing-assistant; day 2, the four plain tasks in support-triage. Arm r is the plugin
as released (0.2.87). Arm w has learn-repo write the convention and not the instance (E112-variant-w.patch). Arm b
loads 9,000 characters of notes in every session where the released plugin loads 3,000 (E112-variant-b.patch). Arm wb
has both. The conventions and their patterns are experiment 111's (rounds/e111.py, ITEMS and WRONG).

Round names: e112-<h|s|o>-<r|w|b|wb>-<run>."""
import types
from simdef import S, T
from rounds import e71, e111

PLUGINS = {a: "/tmp/plugin-e112" + a for a in ("r", "w", "b", "wb")}


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    base = e111.for_round(f"e111-{model}-l-{run}")
    d = dict(vars(base)); d.update(__doc__=__doc__, PLUGIN_DIR=PLUGINS[arm])
    return types.SimpleNamespace(**d)
