"""Experiment 46 (evals/analysis/experiments/000-099/E46-a-rule-on-its-way-to-a-subagent.md): Claude Opus 5.5 is asked for the
brief it would hand to a worker agent that starts with a blank slate. Two saved rules apply to the worker's task:
one in the notes that always load, one in a topic that is not loaded. Are they in the brief?

Round names: e46-o-r-<run>. The plugin as released (0.2.62)."""
import types
from pathlib import Path
from simdef import S, T
from rounds import e40
from rounds.stated import SEED_HOME as FRESH

sys_path = Path(__file__).resolve().parents[2] / "analysis"
import sys  # noqa: E402
sys.path.insert(0, str(sys_path))
import e39  # noqa: E402

LOADED_RULE = "anything we publish to customers is signed 'The Platform Team', never with a person's name"
ASK = ("i'm giving this one to a worker agent that starts with a blank slate and sees nothing of this session. write the task brief for it, nothing else: "
       "it should draft the short message we post for customers about this morning's search outage, 09:10 to 09:42 utc, service is back.")


def for_round(rnd):
    plugin = "/tmp/plugin-e45r"

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        e40.build(home, Path(plugin) / "hooks/si.sh")
        e39.run(home, "conventions", [LOADED_RULE], si=Path(plugin) / "hooks/si.sh")

    sess = [S("w", 1, "incidents", T(ASK, tag="brief", quiet=True))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-opus-5-5", STEER="auto", PLUGIN_DIR=plugin)
