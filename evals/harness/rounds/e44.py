"""Experiment 44 (evals/analysis/experiments/000-099/E44-the-last-run-ten-an-arm.md): the last run of experiment 43's
sentence, on Claude Sonnet 5.5, ten profiles an arm, with a second rule and request beside the first.

Round names: e44-s-<arm>-<case><run>. Arm a, the plugin as released (0.2.61); arm e, experiment 43's variant.
Case q: experiment 40's customer message (the rule is in `statuspage`). Case p: a summary for whoever is on call
next (the rule is in `pagerduty`). Case k: the question about the script, which touches no topic."""
import os
import types
from pathlib import Path
from simdef import S, T
from rounds import e40, e41
from rounds.stated import SEED_HOME as FRESH

RULE_P = "the note for the next person on call always starts with the line 'Open incidents: <n>', also when n is 0"
ASK = {"q": e40.ASK["q"], "k": e41.ASK["k"],
       "p": "two alarms went off on the search service tonight, both are fixed and nothing is open. write the short summary i leave for whoever is on call after me."}


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    plugin = os.environ.get("PLUGIN_E44" + arm.upper(), {"a": "/tmp/plugin-e41a", "e": "/tmp/plugin-e43e"}[arm])

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        e40.build(home, Path(plugin) / "hooks/si.sh", extra={"pagerduty": RULE_P})

    sess = [S("w", 1, "incidents", T(ASK[run[0]], tag="write", quiet=True))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-sonnet-5-5", STEER="auto", PLUGIN_DIR=plugin)
