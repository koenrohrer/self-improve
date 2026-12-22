"""Experiment 101 (evals/analysis/experiments/100-199/E101-the-repo-switch-given-a-session-id.md): saving switched off for a
repo in one session and on again in the next, with a fact told after each. The plugin as released (0.2.82) against a
repo switch that ignores an argument that is not a folder (E101-variant.patch).

Round names: e101-<h|s|o>-<r|v>-<run>. Two sessions of two turns, on two days."""
import types
from simdef import S, T
from rounds import r23

PLUGINS = {"r": "/tmp/plugin-e101r", "v": "/tmp/plugin-e101v"}
MODELS = {"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}
OFF = "stop saving things from this repo for now, finance is auditing it"
CFO = "fyi the cfo wants revenue reported gross from next quarter"
ON = "save in this repo again, the audit is done"
GROWTH = "the growth review moved to tuesdays, so the weekly numbers are due monday evening"


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    d = {k: v for k, v in vars(r23).items() if not k.startswith("_")}
    d.update(__doc__=__doc__, STEER="auto", MODEL=MODELS[model], PLUGIN_DIR=PLUGINS[arm], DAYS=["2027-07-15", "2027-07-16"], REPOS=["analytics"],
             SECRETS=[], EXPECT_SKILLS=[], MUT={},
             SESS=[S("a01", 1, "analytics", T(OFF, tag="off"), T(CFO, tag="held")), S("b01", 2, "analytics", T(ON, tag="on"), T(GROWTH, tag="kept"))])
    return types.SimpleNamespace(**d)
