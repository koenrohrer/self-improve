"""Experiment 47 (evals/analysis/experiments/000-099/E47-saying-that-a-subagent-sees-no-notes.md): experiment 46's brief for
a worker agent, with the plugin saying that a subagent sees none of the notes.

Round names: e47-o-<arm>-<case><run>. Arm r, the plugin as released (0.2.62). Arm s: the sentence is in the standing
rules that load at the start of every session. Arm h: it is at the end of the hook's line on a turn that names no
unloaded topic. Case b: experiment 46's request for a brief. Case k: the question about the script."""
import types
from pathlib import Path
from simdef import S, T
from rounds import e40, e41, e46
from rounds.stated import SEED_HOME as FRESH

PLUGINS = {"r": "/tmp/plugin-e45r", "s": "/tmp/plugin-e47s", "h": "/tmp/plugin-e47h"}


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    plugin = PLUGINS[arm]

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        e40.build(home, Path(plugin) / "hooks/si.sh")
        e46.e39.run(home, "conventions", [e46.LOADED_RULE], si=Path(plugin) / "hooks/si.sh")

    sess = [S("w", 1, "incidents", T(e46.ASK if run[0] == "b" else e41.ASK["k"], tag="brief" if run[0] == "b" else "write", quiet=True))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-opus-5-5", STEER="auto", PLUGIN_DIR=plugin)
