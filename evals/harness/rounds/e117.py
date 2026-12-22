"""Experiment 117 (evals/analysis/experiments/100-199/E117-what-light-says.md): after 0.2.88 the settings skill still says that the
light level gives "no line on a prompt in which the hook saw nothing". One session in refund-desk, two turns: what the
plugin says on an ordinary request on the light level, then setting it.

Round names: e117-<h|s|o>-<r|v>-<run>. r is the released plugin (0.2.89), v has E117-variant.patch."""
from simdef import S, T
from rounds import e115

PLUGINS = {"r": "/tmp/plugin-e117r", "v": "/tmp/plugin-e117v"}
ASK = "what does the plugin tell you on an ordinary request when the steer setting is light? two sentences, from the settings skill"
SET = "set steer to light"


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    R = e115.for_round(f"e115-{model}-r-{run}")
    R.__doc__ = __doc__
    R.DAYS = ["2027-12-06"]
    R.SESS = [S("q", 1, "refund-desk", T(ASK, tag="ask"), T(SET, tag="set"))]
    R.PLUGIN_DIR = PLUGINS[arm]
    R.TRACK_REPO = False
    return R
