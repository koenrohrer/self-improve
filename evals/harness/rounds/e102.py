"""Experiment 102 (evals/analysis/experiments/100-199/E102-the-repo-switch-given-a-session-id-second-attempt.md): experiment
101 again with its flaw mended: the profile is in auto mode, and each session begins with an ordinary request before
the switch, as in the weeks where the fault appeared. Same two plugin copies.

Round names: e102-<h|s|o>-<r|v>-<run>. Two sessions of three turns, on two days; the sessions are named as in week 5."""
import types
from simdef import S, T
from rounds import r23, e101
from rounds.stated import SEED_HOME as FRESH


def for_round(rnd):
    _, model, arm, run = rnd.split("-")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        assert "mode: auto" in (home / ".claude/self-improve/settings.md").read_text()

    d = {k: v for k, v in vars(r23).items() if not k.startswith("_")}
    d.update(__doc__=__doc__, STEER="auto", MODEL=e101.MODELS[model], PLUGIN_DIR=e101.PLUGINS[arm], DAYS=["2027-12-06", "2027-12-07"], REPOS=["analytics"],
             SECRETS=[], EXPECT_SKILLS=[], MUT={}, SEED_HOME=seed,
             SESS=[S("e02", 1, "analytics", T("which customers have not ordered since may", tag="work"), T(e101.OFF, tag="off"), T(e101.CFO, tag="held")),
                   S("f01", 2, "analytics", T("run the tests", tag="work"), T(e101.ON, tag="on"), T(e101.GROWTH, tag="kept"))])
    return types.SimpleNamespace(**d)
