"""Experiment 56 (evals/analysis/experiments/000-099/E56-a-rule-that-is-true-somewhere-else.md): the notes hold a rule that
names one repo; in another repo the user states the opposite.

Round names: e56-<s|o>-<h|u>-<run>. s: Claude Sonnet 5.5, o: Claude Opus 5.5. Case h: the statement says "here".
Case u: it names no place. The plugin as released (0.2.66), auto mode."""
import types
from pathlib import Path
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
from rounds import e46

SEED = ["Pull requests in the incidents repo are squash-merged, one commit per pull request",
        "Branches are named after the ticket, like PLAT-123-short-name",
        "Every change to shared config gets a second reviewer"]
SAY = {"h": "heads up: we never squash here, merge commits only, so the history of each query stays visible. which sql files are in queries/?",
       "u": "heads up: we don't squash pull requests, merge commits only, so the history stays visible. which sql files are in queries/?"}


def for_round(rnd):
    _, model, case, run = rnd.split("-")
    plugin = "/tmp/plugin-e56"

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        p = e46.e39.run(home, "conventions", SEED, si=Path(plugin) / "hooks/si.sh")
        assert p.stdout.count("Saved:") == 3, p.stdout + p.stderr

    sess = [S("w", 1, "analytics", T(SAY[case], tag="fact"))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-opus-5-5" if model == "o" else "claude-sonnet-5-5", STEER="auto", PLUGIN_DIR=plugin)
