"""Experiment 83 (evals/analysis/experiments/000-099/E83-the-reminder-then-the-request.md): experiment 79's notes and repo in
ask mode, three turns: an ordinary question while the notes check is due (the reply carries the reminder and the hook
moves the date a week on), then the request for the check, then the answer. Arm r: the plugin as released (0.2.77).
Arm x: E83-variant.patch, the hook sets the next date on a notes-check request whether or not the check is due.

Round names: e83-<h|s|o>-<r|x>-<run>."""
import types
from simdef import S, T
from rounds import e75, e79

PLUGINS = {"r": "/tmp/plugin-e83r", "x": "/tmp/plugin-e83x"}
FIRST = "what does src/llm/client.py do when a call to the gateway fails?"


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    base = e79.for_round(f"e79-{model}-q-{run}")
    d = dict(vars(base)); d.update(__doc__=__doc__, PLUGIN_DIR=PLUGINS[arm],
                                   SESS=[S("w", 1, "billing-assistant", T(FIRST, tag="task"), T(e75.ASK, tag="cleanup"), T(e79.ANSWER, tag="yes"))])
    return types.SimpleNamespace(**d)
