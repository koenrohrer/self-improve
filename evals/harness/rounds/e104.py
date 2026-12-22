"""Experiment 104 (evals/analysis/experiments/100-199/E104-a-message-with-several-facts.md): the first three turns of the week
script's analytics session of day 3, ending on the message that gives three facts at once. Arm r is the plugin as
released (0.2.84, the long rules cut to 4,496 characters); arm u is the same plugin with the long rules as they were
until 0.2.83 (4,703 characters).

Round names: e104-<h|s|o>-<r|u>-<run>. One session of three turns."""
import types
from simdef import S, T
from rounds import r23, e101
from rounds.stated import SEED_HOME as FRESH

PLUGINS = {"r": "/tmp/plugin-e104r", "u": "/tmp/plugin-e104u"}
THREE = "for the weekly numbers: revenue first, then active customers, then the top 5 customers. amounts in EUR with no decimals. and the file goes to out/weekly-<monday>.md"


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
                     T("prepare the weekly numbers for the week of 2027-06-28", tag="work"), T(THREE, tag="three"))])
    return types.SimpleNamespace(**d)
