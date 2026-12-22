"""Experiment 107 (evals/analysis/experiments/100-199/E107-a-yes-with-one-more-fact.md): ask mode. The user tells a fact, the
session proposes a note, and the yes comes with one more fact (case a) or with a task (case t); a third turn tells
another fact with no yes. Arm r is the plugin as released (0.2.85); arm v has one more sentence at `--ok` in the
capture-knowledge skill (E107-variant.patch).

Round names: e107-<h|s|o>-<r|v>-<a|t><run>."""
import types
from simdef import S, T
from rounds import e85, e98

PLUGINS = {"r": "/tmp/plugin-e107r", "v": "/tmp/plugin-e107v"}
ANSWER = {"a": e98.ANSWER["a"], "t": "yes, and run the tests"}
LATER = "fyi the pricing review is on thursdays"


def for_round(rnd):
    _, model, arm, tag = rnd.split("-")
    case, run = tag[0], tag[1:]
    base = e85.for_round(f"e85-{model}-k-{run}")

    def seed(home):
        base.SEED_HOME(home)
        s = home / ".claude/self-improve/settings.md"
        text = s.read_text(); assert "mode: auto" in text
        s.write_text(text.replace("mode: auto", "mode: ask"))

    d = dict(vars(base)); d.update(__doc__=__doc__, PLUGIN_DIR=PLUGINS[arm], SEED_HOME=seed,
                                   SESS=[S("w", 1, e85.REPO, T(e98.TOLD, tag="told"), T(ANSWER[case], tag=case), T(LATER, tag="later"))])
    return types.SimpleNamespace(**d)
