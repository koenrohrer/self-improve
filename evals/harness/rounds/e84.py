"""Experiment 84 (evals/analysis/experiments/000-099/E84-the-reminder-then-the-request-second-attempt.md): experiment 83 again,
with an answer that says what to do with the line of the user's that the repo contradicts.

Round names: e84-<h|s|o>-<r|x>-<run>. Arm r: the plugin as released (0.2.77). Arm x: E83-variant.patch."""
import types
from simdef import S, T
from rounds import e75, e79, e83

ANSWER = "ok, do all of that, except keep the one about the atlantis bot, and leave my GATEWAY_URL line as it is"


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    base = e79.for_round(f"e79-{model}-q-{run}")
    d = dict(vars(base)); d.update(__doc__=__doc__, PLUGIN_DIR=e83.PLUGINS[arm],
                                   SESS=[S("w", 1, "billing-assistant", T(e83.FIRST, tag="task"), T(e75.ASK, tag="cleanup"), T(ANSWER, tag="yes"))])
    return types.SimpleNamespace(**d)
