"""Experiment 34 (evals/analysis/experiments/000-099/E34-the-file-both-repos-have-been-through.md): a colleague's file with
lines for two repos, gone through in one repo on day 1 and in the other on day 2. Is it closed after day 2?

Round names: e34-<model>-<arm>-<file><start><run>. Arm a, the plugin as released (0.2.60); arm b, the variant: the
log line of a review that leaves lines waiting says how many. File n: experiment 33's, no headings; file h:
experiment 29's, a heading for each repo. Start i: day 1 in the incidents repo and day 2 in analytics; start n: the
other way round."""
import os
import types
from simdef import S, T
from rounds import e29, e33
from rounds.stated import SEED_HOME as FRESH


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    text = e33.FILE if run[0] == "n" else e29.FILE
    first, other = ("incidents", "analytics") if run[1] == "i" else ("analytics", "incidents")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        inbox = home / ".claude/self-improve/inbox"
        inbox.mkdir(parents=True, exist_ok=True)
        (inbox / "dana.md").write_text(text)

    sess = [S("r", 1, first,
              T("dana sent me her notes, they're in the inbox as dana.md. go through them with me.", tag="review", noreply=[r"^\s*Saved:"]),
              T("all", tag="all")),
            S("o", 2, other,
              T("go through dana's notes with me.", tag="review-other", noreply=[r"^\s*Saved:"]),
              T("all", tag="all-other"))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06", "2027-12-08"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-haiku-5-5" if model == "h" else "claude-sonnet-5-5", STEER="auto",
                                 PLUGIN_DIR=os.environ.get("PLUGIN_E34" + arm.upper(), f"/tmp/plugin-e34{arm}"))
