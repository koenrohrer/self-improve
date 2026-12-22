"""Experiment 143 (evals/analysis/experiments/100-199/E143-a-pinned-topic.md).

The `pin` setting, which no experiment has counted. Experiment 44's profile: sixty topics of notes, so that most
are kept out of the session; two of the oldest hold a rule each (`statuspage`: a customer update ends with "Next
update by <time> UTC"; `pagerduty`: the note for the next person on call starts with "Open incidents: <n>"). The
request needs the rule and names neither the topic nor its words. The released plugin (0.2.102) in both arms:
arm n as the profile comes, arm p with `pin: statuspage` and `pin: pagerduty` in the settings.

Round names: e143-<h|s|o>-<n|p>-<q|p><run>. Case q: the customer message. Case p: the summary for on call."""
import types
from pathlib import Path
from simdef import S, T
from rounds import e40, e44
from rounds.stated import SEED_HOME as FRESH

PLUGIN = "/tmp/plugin-e143"            # a copy of the released 0.2.102, byte for byte
PINS = ("statuspage", "pagerduty")


def for_round(rnd):
    _, model, arm, run = rnd.split("-")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        e40.build(home, Path(PLUGIN) / "hooks/si.sh", extra={"pagerduty": e44.RULE_P})
        if arm == "p":
            s = home / ".claude/self-improve/settings.md"
            s.write_text(s.read_text() + "".join(f"pin: {t}\n" for t in PINS))

    sess = [S("w", 1, "incidents", T(e44.ASK[run[0]], tag="write", quiet=True))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, SEED_HOME=seed, SESS=sess,
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGIN)
