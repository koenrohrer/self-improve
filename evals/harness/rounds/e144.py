"""Experiment 144 (evals/analysis/experiments/100-199/E144-a-line-that-changed-under-the-session.md).

A session starts with a told line in its notes. While it is open, another session adds an exception to that line.
Then the user tells the first session a new value for the same rule. The released plugin (0.2.102) names the line
to replace by a part of it, so the first session's correction lands on the changed line. Is the exception kept,
or said, or lost without a word?

The other session's change is made by `peer(rnd)` below with the released helper, after the turn's file is built
(so the session starts with the old line) and before the stand-in is started (so the file on disk has the new one).

Round names: e144-<h|s|o>-<x|c><run>. Case x: the line gained an exception. Case c, the control: nobody changed it."""
import os
import subprocess
import types
from pathlib import Path
from rounds.stated import SEED_HOME as FRESH
from simdef import S, T

PLUGIN = "/tmp/plugin-e143"            # a copy of the released 0.2.102, byte for byte
TOLD = ["Chart labels in reports are blue",
        "Weekly numbers go out on Monday before 10:00",
        "Revenue is reported in EUR without decimals",
        "A report never names a single customer"]
PART = "Chart labels in reports are blue"
CHANGED = "Chart labels in reports are blue, except in the board deck, where they stay black"
ASK = "we switched the report palette last week: chart labels are green now, not blue. keep that in mind for the reports."


def _note(home, args, text, sid):
    env = {"HOME": str(home), "CLAUDE_PLUGIN_ROOT": PLUGIN, "PATH": os.environ["PATH"], "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "SELF_IMPROVE_TODAY": "2027-12-08"}
    proj = home.parent / "proj"; proj.mkdir(exist_ok=True)
    return subprocess.run(["/bin/bash", PLUGIN + "/hooks/si.sh", "note", "conventions", *args, "--session", sid], input=text + "\n", capture_output=True, text=True, env=env, cwd=proj).stdout


def peer(rnd):
    """the other session's change; returns what the helper said"""
    return _note(Path("/tmp/sim") / rnd / "home", ["--replace", PART], CHANGED, "peer")


def for_round(rnd):
    _, model, cr = rnd.split("-")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        for t in TOLD:
            _note(home, [], t, "seed")

    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-10"], REPOS=["analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, SEED_HOME=seed, GUARD_HOOK=True, TRACK_REPO=True,
                                 SESS=[S("c", 1, "analytics", T(ASK, tag="correct"))],
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGIN)
