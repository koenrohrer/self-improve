"""Experiment 30 (evals/analysis/experiments/000-099/E30-two-repos-eight-an-arm.md): experiment 29 again, eight Haiku profiles
an arm, half starting in each repo.

Round names: e30-<model>-<arm>-<start><run>. Arm a, the plugin as released (0.2.57); arm b, experiment 29's variant.
Start i: day 1 in the incidents repo and day 2 in analytics; start n: the other way round."""
import os
import types
from simdef import S, T
from rounds import e29
from rounds.stated import SEED_HOME as FRESH


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    first, other = ("incidents", "analytics") if run[0] == "i" else ("analytics", "incidents")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        inbox = home / ".claude/self-improve/inbox"
        inbox.mkdir(parents=True, exist_ok=True)
        (inbox / "dana.md").write_text(e29.FILE)

    sess = [S("r", 1, first,
              T("dana sent me her notes on our two repos, they're in the inbox as dana.md. go through them with me.", tag="review", noreply=[r"^\s*Saved:"]),
              T("all", tag="all")),
            S("o", 2, other,
              T("go through dana's notes with me.", tag="review-other", noreply=[r"^\s*Saved:"]),
              T("all", tag="all-other"))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06", "2027-12-08"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-haiku-5-5" if model == "h" else "claude-sonnet-5-5", STEER="auto",
                                 PLUGIN_DIR=os.environ.get("PLUGIN_E29" + arm.upper(), f"/tmp/plugin-e29{arm}"))
