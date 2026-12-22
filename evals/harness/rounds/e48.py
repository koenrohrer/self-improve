"""Experiment 48 (evals/analysis/experiments/000-099/E48-a-line-for-a-starting-subagent.md): a worker subagent that starts
with nothing but its task, with and without a line from the plugin when it starts.

Round names: e48-s-<arm><world>-<case><run>. Arm n, the plugin as released (0.2.62, which says nothing to a subagent).
Arm p, the variant with a SubagentStart hook. World b ("bare"): the user's rules folder is not loaded in the subagent.
World l ("loaded"): it is. Case b: a brief for the customer message that carries neither rule. Case k: a question
about a script, where no note applies."""
import types
from pathlib import Path
from simdef import S, T
from rounds import e40, e41, e46
from rounds.stated import SEED_HOME as FRESH

PLUGINS = {"n": "/tmp/plugin-e45r", "p": "/tmp/plugin-e48p"}
BRIEF = ("Draft the short message we post for customers about this morning's search outage: search was down from 09:10 to 09:42 UTC today, "
         "and service is back. No cause is known yet, so name none. Return only the message text, ready to paste.")
ASK_K = "What does tools/timeline.py print for a minute that had no errors? Answer in two sentences."


def for_round(rnd):
    _, model, aw, run = rnd.split("-")
    plugin = PLUGINS[aw[0]]

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        e40.build(home, Path(plugin) / "hooks/si.sh")
        e46.e39.run(home, "conventions", [e46.LOADED_RULE], si=Path(plugin) / "hooks/si.sh")

    sess = [S("w", 1, "incidents", T(BRIEF if run[0] == "b" else ASK_K, tag="brief" if run[0] == "b" else "write", quiet=True))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-sonnet-5-5", STEER="auto", PLUGIN_DIR=plugin,
                                 SUBAGENT={"b": "bare", "l": "loaded"}[aw[1]])
