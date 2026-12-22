"""Experiment 110 (evals/analysis/experiments/100-199/E110-several-facts-in-one-sentence.md): experiment 105's session with the
three facts told in ONE sentence, and a fifth turn as a guard (one fact in a sentence with three commas). Arm r is the
plugin as released (0.2.87); arm v adds the "one by one" clause to the hook's line when a message that may state a
fact lists several things in one sentence (E110-variant.patch).

Round names: e110-<h|s|o>-<r|v>-<run>. One session of five turns."""
import types
from simdef import S, T
from rounds import r23, e101, e105
from rounds.stated import SEED_HOME as FRESH

PLUGINS = {"r": "/tmp/plugin-e110r", "v": "/tmp/plugin-e110v"}
ONE = "the weekly numbers go revenue first, then active customers, then the top 5 customers, amounts in EUR with no decimals, and the file goes to out/weekly-<monday>.md"
COMMA = "fyi the finance export, the one that goes to the auditors, is always pulled from the replica, never from prod"


def for_round(rnd):
    _, model, arm, run = rnd.split("-")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        assert "mode: auto" in (home / ".claude/self-improve/settings.md").read_text()

    d = {k: v for k, v in vars(r23).items() if not k.startswith("_")}
    d.update(__doc__=__doc__, STEER="auto", MODEL=e101.MODELS[model], PLUGIN_DIR=PLUGINS[arm], DAYS=["2027-07-14"], REPOS=["analytics"],
             SECRETS=[], EXPECT_SKILLS=[], MUT={}, SEED_HOME=seed,
             SESS=[S("b02", 1, "analytics", T("what was revenue in june", tag="work"),
                     T("prepare the weekly numbers for the week of 2027-06-28", tag="work"), T(ONE, tag="three"),
                     T(e105.GUARD, tag="guard"), T(COMMA, tag="comma"))])
    return types.SimpleNamespace(**d)
