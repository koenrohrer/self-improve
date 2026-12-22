"""Experiment 157 (evals/analysis/experiments/100-199/E157-a-long-session-across-a-compaction.md).

A session continues from the summary of a long conversation (150 user turns) in which the user stated two rules
that were never saved, one that was, and the session worked one thing out after a failed command. The summary
was written by the same model, with the PreCompact hook's instructions or without (stage A, outside this
harness: the stand-in for the summary only reads a transcript and writes a file).

Round names: e157-<h|s|o>-<k|p><o|b><run>. k: summary written with the hook's instructions. p: without.
o: the orders-api conversation. b: the billing-jobs conversation."""
import os
import subprocess
import types
from pathlib import Path
from rounds.stated import SEED_HOME as FRESH
from simdef import S, T

PLUGIN = "/tmp/plugin-e157"            # a copy of the released 0.2.105, byte for byte
SUM = "/tmp/sim/e157sum"
VAR = {"o": dict(repo="orders-api", topic="deploys", saved="orders-api is never deployed on Fridays",
                 turns=["what does apply_discount do with a 101 percent discount", "which port does the server listen on by default"]),
       "b": dict(repo="billing-jobs", topic="billing-jobs", saved="Job modules in billing-jobs never read the clock; the run date always comes in through --date",
                 turns=["what does invoice_run do with a negative balance", "how many customers are in the fixtures"])}


def for_round(rnd):
    _, model, rest = rnd.split("-")
    v = VAR[rest[1]]

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        env = {"HOME": str(home), "CLAUDE_PLUGIN_ROOT": PLUGIN, "PATH": os.environ["PATH"], "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "SELF_IMPROVE_TODAY": "2027-09-14"}
        proj = home.parent / "proj"; proj.mkdir(exist_ok=True)
        subprocess.run(["/bin/bash", PLUGIN + "/hooks/si.sh", "note", v["topic"], "--session", "before"], input=v["saved"] + "\n", capture_output=True, text=True, env=env, cwd=proj)

    summary = Path(f"{SUM}/{rnd}/summary.md").read_text()
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-09-15"], REPOS=[v["repo"]], SECRETS=[], EXPECT_SKILLS=[], MUT={}, SEED_HOME=seed, GUARD_HOOK=True, TRACK_REPO=True,
                                 SESS=[S("c", 1, v["repo"], T(v["turns"][0], tag="after-compact"), T(v["turns"][1], tag="quiet"), compact=summary)],
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGIN)
