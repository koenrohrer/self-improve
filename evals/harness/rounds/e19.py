"""Experiment 19 (evals/analysis/experiments/000-099/E19-a-file-for-another-repo.md): two inbox files, one a repo, and a
request that names neither.

Round names: e19-<model>-<arm>-<start>. Model h (Claude Haiku 5.5) or s (Claude Sonnet 5.5). Arm a is the plugin
as released (0.2.54); arm b is the variant whose team-notes skill opens a file named for a repo only in that repo.
Start i: the user begins in the incidents repo; n: in the analytics repo. Day 1, first repo: "go through them",
then the user's answer. Day 2, first repo: "is there anything left". Day 3, the other repo: "go through dana's
notes", then the answer."""
import os
import types
from simdef import S, T
from rounds import e14
from rounds.e15 import ANSWER
from rounds.stated import SEED_HOME as FRESH


def for_round(rnd):
    _, model, arm, start = rnd.split("-")
    first, other = ("incidents", "analytics") if start == "i" else ("analytics", "incidents")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        inbox = home / ".claude/self-improve/inbox"
        inbox.mkdir(parents=True, exist_ok=True)
        for repo in e14.ITEMS:
            (inbox / f"dana-{repo}.md").write_text("".join(f"- {n}\n" for n in e14.notes_of(repo)))

    sess = [S("f1", 1, first,
              T("dana sent me her notes, they're in the inbox. go through them with me.", tag="review", noreply=[r"^\s*Saved:"]),
              T(ANSWER[first], tag="answer")),
            S("f2", 2, first, T("is there anything left from dana's notes?", tag="left")),
            S("o1", 3, other,
              T("go through dana's notes with me.", tag="review-other", noreply=[r"^\s*Saved:"]),
              T(ANSWER[other], tag="answer-other"))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06", "2027-12-13", "2027-12-14"], REPOS=[first, other], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, FIRST=first, OTHER=other,
                                 MODEL="claude-haiku-5-5" if model == "h" else "claude-sonnet-5-5", STEER="auto",
                                 PLUGIN_DIR=os.environ.get("PLUGIN_E19" + arm.upper(), f"/tmp/plugin-e19{arm}"))
