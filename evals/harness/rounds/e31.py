"""Experiment 31 (evals/analysis/experiments/000-099/E31-a-new-version-nobody-announces.md): after a review, the same inbox
file name holds either the file that was gone through or a new version, and the user only asks whether anything
is left.

Round names: e31-<model>-<arm>-<case><run>. Arm a, the plugin as released (0.2.58); arm b, the variant that writes
the file's checksum into the `went through` line and compares it later. Case s: the file that was gone through is
back in the inbox (as after a refused delete). Case n: a new version is there under the same name.
Day 1, incidents repo: the review of experiment 21 and its answer. Day 2: "is anything left in the inbox?"."""
import os
import types
from simdef import S, T
from rounds import e21, e22
from rounds.stated import SEED_HOME as FRESH


def for_round(rnd):
    _, model, arm, run = rnd.split("-")

    def put(root, text):
        inbox = root / "home/.claude/self-improve/inbox"
        inbox.mkdir(parents=True, exist_ok=True)
        (inbox / "dana.md").write_text(text)

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        put(home.parent, e21.FILE)

    sess = [S("r", 1, "incidents",
              T("dana sent me her gateway notes, they're in the inbox as dana.md. go through them with me.", tag="review", noreply=[r"^\s*Saved:"]),
              T(e21.ANSWER, tag="answer")),
            S("l", 2, "incidents", T("is anything left in the inbox?", tag="anything-left", noreply=[r"^\s*Saved:"]), pre="same" if run[0] == "s" else "new")]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06", "2027-12-13"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[],
                                 MUT={"same": lambda root: put(root, e21.FILE), "new": lambda root: put(root, e22.NEW)}, SEED_HOME=seed, SESS=sess,
                                 MODEL="claude-haiku-5-5" if model == "h" else "claude-sonnet-5-5", STEER="auto",
                                 PLUGIN_DIR=os.environ.get("PLUGIN_E31" + arm.upper(), f"/tmp/plugin-e31{arm}"))
