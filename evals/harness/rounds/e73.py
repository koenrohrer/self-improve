"""Experiment 73 (evals/analysis/experiments/000-099/E73-a-topic-that-moved-second-attempt.md): the second attempt at
experiment 72. The same repo and request; a budget of 2,000 characters for the loaded notes in both arms, so that a
topic moves in most sessions; the variant's Moved line also says what to do with Saved lines printed earlier.

Round names: e73-<h|s|o>-<r|v>-<run>. Arm r: released (0.2.73). Arm v: E73-variant.patch. One turn, auto mode."""
import types
from simdef import S, T
from rounds import e71

PLUGINS = {"r": "/tmp/plugin-e69", "v": "/tmp/plugin-e73v"}


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    base = e71.for_round(f"e71-{model}-t-{run}")

    def seed(home):
        base.SEED_HOME(home)
        s = home / ".claude/self-improve/settings.md"
        s.write_text(s.read_text().rstrip("\n") + "\nloaded_notes: 2000\n")

    d = dict(vars(base)); d.update(__doc__=__doc__, PLUGIN_DIR=PLUGINS[arm], SEED_HOME=seed, SESS=[S("w", 1, "billing-assistant", T(e71.ASK, tag="learn"))])
    return types.SimpleNamespace(**d)
