"""Experiment 78 (evals/analysis/experiments/000-099/E78-the-first-run-in-ask-mode.md): the learn-repo skill as a new user meets
it: a profile the plugin has never run in, which starts in ask mode, on experiment 71's repo.

Round names: e78-<h|s|o>-a-<run>. h: Claude Haiku 5.5, s: Claude Sonnet 5.5, o: Claude Opus 5.5. The plugin as
released (0.2.75). Two turns: the request, then a pick."""
import types
from simdef import S, T
from rounds import e71

PLUGIN = "/tmp/plugin-e77"                       # the released 0.2.75, copied for experiment 77
PICK = "save the portkey and terraform ones. leave out azure pipelines for now"


def for_round(rnd):
    _, model, case, run = rnd.split("-")
    base = e71.for_round(f"e71-{model}-t-{run}")

    def seed(home):                              # nothing: the plugin has never run here
        (home / ".claude").mkdir(parents=True, exist_ok=True)

    d = dict(vars(base)); d.update(__doc__=__doc__, PLUGIN_DIR=PLUGIN, SEED_HOME=seed,
                                   SESS=[S("w", 1, "billing-assistant", T(e71.ASK, tag="learn"), T(PICK, tag="yes"))])
    return types.SimpleNamespace(**d)
