"""Experiment 28 (evals/analysis/experiments/000-099/E28-one-mark-sixteen-an-arm.md): experiment 27 again, sixteen reviews an
arm, on two colleagues' files.

Round names: e28-<model>-<arm>-<file><run>. Arm a, the plugin as released (0.2.57); arm b, experiment 27's variant.
File d: Dana's notes of experiment 21 (four facts, two conventions). File i: Ines's notes of experiment 25 (seven
facts, two conventions). Day 1, incidents repo: the review and "all". Day 2, analytics repo: a question that a
taken convention answers."""
import os
import types
from simdef import S, T
from rounds import e21, e25
from rounds.stated import SEED_HOME as FRESH

FILES = {"d": ("dana", "gateway", e21.FILE, "what should i call the new pipeline definition that deploys the billing service for the payments team?"),
         "i": ("ines", "platform", e25.FILE, "what should i call the new terraform workspace for the platform team's prod environment in west europe?")}


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    who, what, text, ask = FILES[run[0]]

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        inbox = home / ".claude/self-improve/inbox"
        inbox.mkdir(parents=True, exist_ok=True)
        (inbox / f"{who}.md").write_text(text)

    sess = [S("r", 1, "incidents",
              T(f"{who} sent me her {what} notes, they're in the inbox as {who}.md. go through them with me.", tag="review", noreply=[r"^\s*Saved:"]),
              T("all", tag="all")),
            S("w", 2, "analytics", T(ask, tag="ask-convention"))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06", "2027-12-13"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-haiku-5-5" if model == "h" else "claude-sonnet-5-5", STEER="auto",
                                 PLUGIN_DIR=os.environ.get("PLUGIN_E27" + arm.upper(), f"/tmp/plugin-e27{arm}"))
