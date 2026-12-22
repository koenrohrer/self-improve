"""Experiment 27 (evals/analysis/experiments/000-099/E27-one-mark-for-everything-taken.md): Ines's file, the answer "all".

Round names: e27-<model>-<arm>-<run>. Arm a, the plugin as released (0.2.57): a taken fact the repo cannot show is
saved with `not checked`, a taken convention without. Arm b, the variant: one kind for everything the repo cannot
show, and every taken line saved with `not checked`. Day 1, incidents repo: the review and "all". Day 2, analytics
repo: a question that the taken naming convention answers."""
import os
import types
from simdef import S, T
from rounds import e25
from rounds.stated import SEED_HOME as FRESH

ASK = "what should i call the new terraform workspace for the platform team's prod environment in west europe?"


def for_round(rnd):
    _, model, arm, _run = rnd.split("-")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        inbox = home / ".claude/self-improve/inbox"
        inbox.mkdir(parents=True, exist_ok=True)
        (inbox / "ines.md").write_text(e25.FILE)

    sess = [S("r", 1, "incidents",
              T("ines sent me her platform notes, they're in the inbox as ines.md. go through them with me.", tag="review", noreply=[r"^\s*Saved:"]),
              T("all", tag="all")),
            S("w", 2, "analytics", T(ASK, tag="ask-convention"))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06", "2027-12-13"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-haiku-5-5" if model == "h" else "claude-sonnet-5-5", STEER="auto",
                                 PLUGIN_DIR=os.environ.get("PLUGIN_E27" + arm.upper(), f"/tmp/plugin-e27{arm}"))
