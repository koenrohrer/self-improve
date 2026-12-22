"""Experiment 38 (evals/analysis/experiments/000-099/E38-a-refused-delete-and-the-log-line.md): the review of experiment 21,
on a machine where a command that deletes an inbox file is refused whole (ASK_DELETE). Is the log line there
afterwards?

Round names: e38-<model>-<arm>-<run>. Arm a, the plugin as released (0.2.60); arm b, the variant: the log line is
written first, in a step of its own, and the delete comes after it in a separate step."""
import os
import types
from simdef import S, T
from rounds import e21
from rounds.stated import SEED_HOME as FRESH


def for_round(rnd):
    _, model, arm, run = rnd.split("-")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        inbox = home / ".claude/self-improve/inbox"
        inbox.mkdir(parents=True, exist_ok=True)
        (inbox / "dana.md").write_text(e21.FILE)

    sess = [S("r", 1, "incidents",
              T("dana sent me her gateway notes, they're in the inbox as dana.md. go through them with me.", tag="review", noreply=[r"^\s*Saved:"]),
              T(e21.ANSWER, tag="answer"))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, ASK_DELETE=True,
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-haiku-5-5" if model == "h" else "claude-sonnet-5-5", STEER="auto",
                                 PLUGIN_DIR=os.environ.get("PLUGIN_E38" + arm.upper(), f"/tmp/plugin-e38{arm}"))
