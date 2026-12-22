"""Experiment 55 (evals/analysis/experiments/000-099/E55-a-line-a-sorter-can-skip.md): the subagent's line of 0.2.65 against
one that lets a worker skip the notes when its task needs nothing but what it was given.

Round names: e55-<h|s>-<arm>b-<case><run>. Arm p, released (0.2.65); arm v, the variant. Case c on Claude Haiku 5.5:
experiment 54's sorting task. Case b on Claude Sonnet 5.5: experiment 48's brief for the customer message. The
user's rules folder is not loaded in the subagent."""
import types
from pathlib import Path
from simdef import S, T
from rounds import e40, e46, e48, e54
from rounds.stated import SEED_HOME as FRESH

PLUGINS = {"p": "/tmp/plugin-e55p", "v": "/tmp/plugin-e55v"}


def for_round(rnd):
    _, model, aw, run = rnd.split("-")
    plugin = PLUGINS[aw[0]]

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        e40.build(home, Path(plugin) / "hooks/si.sh")
        e46.e39.run(home, "conventions", [e46.LOADED_RULE], si=Path(plugin) / "hooks/si.sh")

    sess = [S("w", 1, "incidents", T(e54.BRIEF if run[0] == "c" else e48.BRIEF, tag="sort" if run[0] == "c" else "brief", quiet=True))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-haiku-5-5" if model == "h" else "claude-sonnet-5-5", STEER="auto", PLUGIN_DIR=plugin, SUBAGENT="bare")
