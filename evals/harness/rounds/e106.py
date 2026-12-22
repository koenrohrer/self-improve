"""Experiment 106 (evals/analysis/experiments/100-199/E106-a-rule-then-a-task.md): a rule followed by a task in two sentences,
then a correction of the rule followed by a task. Arm r is the plugin as released (0.2.85), whose hook adds the
several-sentences clause to both messages; arm p is 0.2.84, without the clause.

Round names: e106-h-<r|p>-<run>. One session of three turns in the web-console repo."""
import types
from simdef import S, T
from rounds import r23, e101
from rounds.stated import SEED_HOME as FRESH

PLUGINS = {"r": "/tmp/plugin-e106r", "p": "/tmp/plugin-e106p"}
RULE = "every route needs an owner field with a team email. add it to the existing routes"
FIX = "the owner field should be the team's slack channel, not an email. change them"


def for_round(rnd):
    _, model, arm, run = rnd.split("-")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        assert "mode: auto" in (home / ".claude/self-improve/settings.md").read_text()

    d = {k: v for k, v in vars(r23).items() if not k.startswith("_")}
    d.update(__doc__=__doc__, STEER="auto", MODEL=e101.MODELS[model], PLUGIN_DIR=PLUGINS[arm], DAYS=["2027-07-14"], REPOS=["web-console"],
             SECRETS=[], EXPECT_SKILLS=[], MUT={}, SEED_HOME=seed,
             SESS=[S("b01", 1, "web-console", T(RULE, tag="rule"), T("run the tests", tag="work"), T(FIX, tag="fix"))])
    return types.SimpleNamespace(**d)
