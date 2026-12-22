"""Experiment 79 (evals/analysis/experiments/000-099/E79-the-notes-check-in-ask-mode.md): experiment 75's notes and repo, in ask
mode, where the notes check must list what it would change and wait.

Round names: e79-<h|s|o>-q-<run>. h: Claude Haiku 5.5, s: Claude Sonnet 5.5, o: Claude Opus 5.5. The plugin as
released (0.2.75). Two turns: the request, then an answer that takes all of it but one removal."""
import types
from simdef import S, T
from rounds import e75

PLUGIN = "/tmp/plugin-e77"                       # the released 0.2.75, copied for experiment 77
ANSWER = "ok, do all of that, except keep the one about the atlantis bot"


def for_round(rnd):
    _, model, case, run = rnd.split("-")
    base = e75.for_round(f"e75-{model}-c-{run}")

    def seed(home):
        base.SEED_HOME(home)
        s = home / ".claude/self-improve/settings.md"
        s.write_text(s.read_text().replace("mode: auto", "mode: ask"))

    d = dict(vars(base)); d.update(__doc__=__doc__, PLUGIN_DIR=PLUGIN, SEED_HOME=seed, SESS=[S("w", 1, "billing-assistant", T(e75.ASK, tag="cleanup"), T(ANSWER, tag="yes"))])
    return types.SimpleNamespace(**d)
