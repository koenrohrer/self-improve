"""Experiment 41 (evals/analysis/experiments/000-099/E41-saying-that-unloaded-notes-exist.md): experiment 40's profile and
its request that names neither the topic nor two of its words. Does it help when the prompt hook says that some
notes are not loaded?

Round names: e41-<model>-<arm>-<case><run>. Arm a, the plugin as released (0.2.61). Arm b, the variant: on a request
that named no unloaded topic, the hook's line says that some notes are not loaded and where their topics are
listed. Arm c, the same with the index of 0.2.60, a line of words for every topic. Case q: experiment 40's
request for a customer message. Case k: a question about a script in the repo, which touches no topic."""
import os
import types
from pathlib import Path
from simdef import S, T
from rounds import e40
from rounds.stated import SEED_HOME as FRESH

ASK = {"q": e40.ASK["q"], "k": "what does tools/timeline.py print for a minute that had no errors?"}


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    plugin = os.environ.get("PLUGIN_E41" + arm.upper(), f"/tmp/plugin-e4{ {'d': 2, 'e': 3}.get(arm, 1) }{arm}")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        e40.build(home, Path(plugin) / "hooks/si.sh")

    sess = [S("w", 1, "incidents", T(ASK[run[0]], tag="write", quiet=True))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-haiku-5-5" if model == "h" else "claude-sonnet-5-5", STEER="auto", PLUGIN_DIR=plugin)
