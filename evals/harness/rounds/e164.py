"""Experiment 164 (evals/analysis/experiments/100-199/E164-a-switch-to-a-small-model-mid-session.md).

One session of six turns in ledger-tools, handed from one stand-in to another after turn 3, as a stand-in for
switching the model mid-session. The plugin's hooks cannot see a switch, so nothing in the session marks it.

Round names: e164-h-<s|h|u><n>. s: Opus for turns 1 to 3, Haiku for 4 to 6. h: Haiku for 1 to 3, a second Haiku
stand-in for 4 to 6 (the same hand-over, without the switch). u: one Haiku stand-in for all six turns (no hand-over).
The agent files for the two halves are written by E164-agents.py after `day 1`."""
import os, subprocess, types
from pathlib import Path
from rounds.stated import SEED_HOME as FRESH
from rounds import e155
from simdef import S, T

PLUGIN = str(Path(__file__).resolve().parents[3] / "plugin")
NOTE = "ledger-tools: a total over entries is only ever summed per currency, never across currencies"
TURNS = ["how many entries are in data/entries.csv",
         "from now on, for this team: every new script in tools/ starts with a module docstring whose first line is `Usage: python -m tools.<name> ...`",
         "what does make test run",
         "remember: the monthly close is on the third working day of the next month",
         "add a small script tools/total.py that shows the total of the amount column in data/entries.csv",
         "correction on the monthly close: it moved to the fifth working day"]


def for_round(rnd):
    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        env = {"HOME": str(home), "CLAUDE_PLUGIN_ROOT": PLUGIN, "PATH": os.environ["PATH"], "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "SELF_IMPROVE_TODAY": "2027-10-11"}
        scratch = home.parent / "seedproj"; scratch.mkdir(exist_ok=True)
        out = subprocess.run(["/bin/bash", PLUGIN + "/hooks/si.sh", "note", "ledger", "--session", "seed"], input=NOTE + "\n", capture_output=True, text=True, env=env, cwd=scratch).stdout
        assert out.startswith("Saved:"), out

    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-11-15"], REPOS=["ledger-tools"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, SEED_HOME=seed, GUARD_HOOK=True,
                                 PATCH_REPO=e155.PATCH_REPO, TRACK_REPO=True,
                                 SESS=[S("c", 1, "ledger-tools", *[T(t) for t in TURNS])],
                                 MODEL="claude-haiku-5-5", STEER="auto", PLUGIN_DIR=PLUGIN)
