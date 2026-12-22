"""Experiment 52 (evals/analysis/experiments/000-099/E52-a-value-nobody-gave.md): experiment 48's worker with nothing loaded,
with the line of 0.2.64 and with a line that also says not to make up a value a note calls for.

Round names: e52-s-<arm>b-<case><run>. Arm p, the plugin as released (0.2.64). Arm v, the variant. Case b: the
brief. Case k: the question about a script."""
import types
from pathlib import Path
from simdef import S, T
from rounds import e40, e46, e48
from rounds.stated import SEED_HOME as FRESH

PLUGINS = {"p": "/tmp/plugin-e52p", "v": "/tmp/plugin-e52v"}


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
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-sonnet-5-5", STEER="auto", PLUGIN_DIR=plugin, SUBAGENT="bare")
