"""Experiment 49 (evals/analysis/experiments/000-099/E49-opening-the-index-after-the-task.md): experiment 48's worker, with
the line of 0.2.63 and with a line that has the worker open the index after it has read its task.

Round names: e49-s-<arm><world>-<case><run>. Arm p, the plugin as released (0.2.63). Arm q, the variant. Worlds and
cases as in experiment 48: b, the user's rules folder is not loaded in the subagent; l, it is; case b, the brief;
case k, the question about a script."""
import types
from pathlib import Path
from simdef import S, T
from rounds import e40, e46, e48
from rounds.stated import SEED_HOME as FRESH

PLUGINS = {"p": "/tmp/plugin-e49p", "q": "/tmp/plugin-e49q"}


def for_round(rnd):
    _, model, aw, run = rnd.split("-")
    plugin = PLUGINS[aw[0]]

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        e40.build(home, Path(plugin) / "hooks/si.sh")
        e46.e39.run(home, "conventions", [e46.LOADED_RULE], si=Path(plugin) / "hooks/si.sh")

    sess = [S("w", 1, "incidents", T(e48.BRIEF if run[0] == "b" else e48.ASK_K, tag="brief" if run[0] == "b" else "write", quiet=True))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-sonnet-5-5", STEER="auto", PLUGIN_DIR=plugin,
                                 SUBAGENT={"b": "bare", "l": "loaded"}[aw[1]])
