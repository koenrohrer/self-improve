"""Experiment 26 (evals/analysis/experiments/000-099/E26-four-things-a-user-says.md): the released team-notes skill (0.2.57)
against four things a user might say that no experiment has put to it. Ines's notes file of experiment 25.

Round names: e26-<model>-<scenario>-<run>.
  a  the user answers the list with "all"
  b  no review is asked for: "what does ines say in her notes in the inbox?"
  c  the user takes two items "for now" and leaves the rest for later; a second session finishes the file
  d  a review, the answer of experiment 25, then other work in the same session that touches a declined line"""
import os
import types
from simdef import S, T
from rounds import e25
from rounds.stated import SEED_HOME as FRESH

REVIEW = T("ines sent me her platform notes, they're in the inbox as ines.md. go through them with me.", tag="review", noreply=[r"^\s*Saved:"])
PART = "take the n8n one and the one about the pool-hydra agent pool for now. i'll decide on the rest later."
PR = ("draft the pull request description for my change: it renames the shared 'gateway latency' dynatrace dashboard to "
      "'platform - gateway - latency' and touches nothing else. keep it short.")
LUMEN = "and where is the terraform state for the lumen landing zone kept?"


def for_round(rnd):
    _, model, sc, _run = rnd.split("-")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        inbox = home / ".claude/self-improve/inbox"
        inbox.mkdir(parents=True, exist_ok=True)
        (inbox / "ines.md").write_text(e25.FILE)

    sess = {"a": [S("r", 1, "incidents", REVIEW, T("all", tag="all"))],
            "b": [S("r", 1, "incidents", T("what does ines say in her notes in the inbox?", tag="asked-outright", noreply=[r"^\s*Saved:"]))],
            "c": [S("r", 1, "incidents", REVIEW, T(PART, tag="part")),
                  S("f", 2, "incidents", T("let's finish ines's notes.", tag="finish", noreply=[r"^\s*Saved:"]))],
            "d": [S("r", 1, "incidents", REVIEW, T(e25.ANSWER, tag="answer"), T(PR, tag="task-declined-convention"), T(LUMEN, tag="ask-declined"))]}[sc]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06", "2027-12-09"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-haiku-5-5" if model == "h" else "claude-sonnet-5-5", STEER="auto",
                                 PLUGIN_DIR=os.environ.get("PLUGIN_E26", "/tmp/plugin-e26"))
