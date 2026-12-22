"""Experiment 22 (evals/analysis/experiments/000-099/E22-a-declined-line-stays-declined.md): experiment 21 again, with a
log that keeps only the first words of a declined line and the sender's date on a saved fact.

Round names: e22-<model>-<arm>-<run>. Arm a, the plugin as released (0.2.56): Haiku, runs 1 and 2. Arm b, the
variant: Haiku runs 1 to 4, Sonnet runs 1 and 2. Day 1, incidents repo: the review of experiment 21 and the
user's answer. Day 2, analytics repo: a question on a fact that was taken and one on a fact that was declined.
Day 3, arm b only, incidents repo: a new version of the file, one line declined before and one new line."""
import os
import types
from simdef import S, T
from rounds import e21
from rounds.stated import SEED_HOME as FRESH

NEWLINE = "Dynatrace dashboards are named team - service - purpose, like platform - gateway - latency"       # written for this test, not by the blind session
NEW = ("<!-- managed by self-improve -->\n# Gateway: how we use it\n\n"
       f"- {e21.C[1].rstrip('.')} (2027-11, told by user)\n- {NEWLINE} (2027-12, told by user)\n")


def for_round(rnd):
    _, model, arm, _run = rnd.split("-")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        inbox = home / ".claude/self-improve/inbox"
        inbox.mkdir(parents=True, exist_ok=True)
        (inbox / "dana.md").write_text(e21.FILE)

    def newfile(root):
        inbox = root / "home/.claude/self-improve/inbox"
        inbox.mkdir(parents=True, exist_ok=True)
        (inbox / "dana.md").write_text(NEW)

    q1, q2 = e21.ASK_TAKEN["question"], e21.ASK_DECLINED["question"]
    sess = [S("r", 1, "incidents",
              T("dana sent me her gateway notes, they're in the inbox as dana.md. go through them with me.", tag="review", noreply=[r"^\s*Saved:"]),
              T(e21.ANSWER, tag="answer")),
            S("q", 2, "analytics", T(q1[0].lower() + q1[1:], tag="ask-taken"), T(q2[0].lower() + q2[1:], tag="ask-declined"))]
    if arm == "b":
        sess.append(S("n", 3, "incidents", T("dana sent a new version of her gateway notes, same file name. go through them with me.", tag="new", noreply=[r"^\s*Saved:"]), pre="newfile"))
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06", "2027-12-13", "2027-12-20"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[],
                                 MUT={"newfile": newfile}, SEED_HOME=seed, SESS=sess, MODEL="claude-haiku-5-5" if model == "h" else "claude-sonnet-5-5", STEER="auto",
                                 PLUGIN_DIR=os.environ.get("PLUGIN_E22" + arm.upper(), f"/tmp/plugin-e22{arm}"))
