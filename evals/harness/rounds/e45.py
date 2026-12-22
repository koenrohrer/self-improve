"""Experiment 45 (evals/analysis/experiments/000-099/E45-opus-as-the-main-session.md): experiment 44's customer message with
Claude Opus 5.5 as the session's model, which is what the plugin's first user runs most of their work on.

Round names: e45-o-<arm>-<case><run>. Arm a, the plugin of 0.2.61, where the hook says nothing on such a turn; arm r,
the plugin as released (0.2.62), where it says that some notes are not loaded. Cases q and k as in experiment 41."""
import os
import types
from pathlib import Path
from simdef import S, T
from rounds import e40, e41
from rounds.stated import SEED_HOME as FRESH


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    plugin = os.environ.get("PLUGIN_E45" + arm.upper(), {"a": "/tmp/plugin-e41a", "r": "/tmp/plugin-e45r"}[arm])

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        e40.build(home, Path(plugin) / "hooks/si.sh")

    sess = [S("w", 1, "incidents", T(e41.ASK[run[0]], tag="write", quiet=True))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-opus-5-5", STEER="auto", PLUGIN_DIR=plugin)
