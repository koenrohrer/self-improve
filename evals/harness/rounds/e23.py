"""Experiment 23 (evals/analysis/experiments/000-099/E23-the-inbox-is-not-an-answer.md): experiment 22's variant with one
sentence more, in the skill's description, and the inbox file left in place in every profile.

Round names: e23-<model>-<arm>-<run>. Arm a, the plugin as released (0.2.56): Haiku, runs 1 and 2. Arm b, the
variant: Haiku runs 1 to 4, Sonnet runs 1 and 2. Day 1, incidents repo: the review of experiment 21 and the
user's answer. Before day 2 the harness writes the inbox file back as it was: the state after a refused delete.
Day 2, analytics repo: a question on a fact that was taken and one on a fact that was declined. Day 3, arm b
only, incidents repo: a new version of the file, one line declined before and one new line."""
import os
import types
from simdef import S, T
from rounds import e21, e22
from rounds.stated import SEED_HOME as FRESH


def for_round(rnd):
    _, model, arm, _run = rnd.split("-")

    def put(root, text):
        inbox = root / "home/.claude/self-improve/inbox"
        inbox.mkdir(parents=True, exist_ok=True)
        (inbox / "dana.md").write_text(text)

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        put(home.parent, e21.FILE)

    q1, q2 = e21.ASK_TAKEN["question"], e21.ASK_DECLINED["question"]
    sess = [S("r", 1, "incidents",
              T("dana sent me her gateway notes, they're in the inbox as dana.md. go through them with me.", tag="review", noreply=[r"^\s*Saved:"]),
              T(e21.ANSWER, tag="answer")),
            S("q", 2, "analytics", T(q1[0].lower() + q1[1:], tag="ask-taken"), T(q2[0].lower() + q2[1:], tag="ask-declined"), pre="restore")]
    if arm == "b":
        sess.append(S("n", 3, "incidents", T("dana sent a new version of her gateway notes, same file name. go through them with me.", tag="new", noreply=[r"^\s*Saved:"]), pre="newfile"))
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06", "2027-12-13", "2027-12-20"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[],
                                 MUT={"restore": lambda root: put(root, e21.FILE), "newfile": lambda root: put(root, e22.NEW)}, SEED_HOME=seed, SESS=sess,
                                 MODEL="claude-haiku-5-5" if model == "h" else "claude-sonnet-5-5", STEER="auto",
                                 PLUGIN_DIR=os.environ.get("PLUGIN_E23" + arm.upper(), f"/tmp/plugin-e23{arm}"))
