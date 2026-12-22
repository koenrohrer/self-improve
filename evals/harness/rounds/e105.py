"""Experiment 105 (evals/analysis/experiments/100-199/E105-saving-all-of-a-message.md): experiment 104's session with a fourth
turn as a guard (a fact and a one-off in one message). Arm r is the plugin as released (0.2.84); arm a adds a clause to
the hook's line when a message that may state a fact has several sentences (E105-variant-a.patch); arm b adds a line to
what the note command prints after it saved one line (E105-variant-b.patch).

Round names: e105-<h|s|o>-<r|a|b>-<run>. One session of four turns."""
import types
from simdef import S, T
from rounds import r23, e101, e104
from rounds.stated import SEED_HOME as FRESH

PLUGINS = {"r": "/tmp/plugin-e105r", "a": "/tmp/plugin-e105a", "b": "/tmp/plugin-e105b"}
GUARD = "we never count refunded orders as revenue. just this once leave the top 5 out, finance only wants the totals today"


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
                     T("prepare the weekly numbers for the week of 2027-06-28", tag="work"), T(e104.THREE, tag="three"), T(GUARD, tag="guard"))])
    return types.SimpleNamespace(**d)
