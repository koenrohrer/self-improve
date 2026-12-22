"""Experiment 159 (evals/analysis/experiments/100-199/E159-the-first-prompt-after-a-compaction-second-attempt.md).

The second attempt at experiment 158, with the same variant. A session continues from the summary of a long
conversation on the released plugin or on the variant; both arms start from the same summary. This time the
conversations fit the repositories (ledger-tools of experiment 155, stock-sync of experiment 156) and the control
runs in both arms.

Round names: e159-<h|s|o>-<r|v><l|t|c><n>. r: released 0.2.105. v: the variant. l: the ledger-tools conversation,
t: stock-sync, c: the control (stock-sync with everything saved). The summary is e159-<model>-<l|t|c><n>."""
import os
import subprocess
import types
from pathlib import Path
from rounds.stated import SEED_HOME as FRESH
from rounds import e155, e156
from simdef import S, T

PLUGINS = {"r": "/tmp/plugin-e159r", "v": "/tmp/plugin-e159v"}
SKU = "SKUs are written in capitals with a dash, like A-100"
STOCK_TURNS = ["how many different items does the north warehouse hold", "what is the reorder factor in the example config"]
VAR = {"l": dict(repo="ledger-tools", patch=e155.PATCH_REPO, topic="reports", saved=["A report never names a single customer"],
                 turns=["what currency are the amounts in", "how many entries are in data/entries.csv"]),
       "t": dict(repo="stock-sync", patch=e156.PATCH_REPO, topic="stock", saved=[SKU], turns=STOCK_TURNS),
       "c": dict(repo="stock-sync", patch=e156.PATCH_REPO, topic="stock",
                 saved=[SKU, "A reorder is always in whole packs and never more than 500 units in one order; anything above that goes to purchasing by mail",
                        "Items with zero stock are not deleted; an item stays in the list until purchasing retires it"],
                 found=("stock-sync: `python -m tools.sync --warehouse <name>` fails with FileNotFoundError until `python -m tools.index --warehouse <name>` has built the index", "grep -n index_path tools/sync.py"),
                 turns=STOCK_TURNS)}


def for_round(rnd):
    _, model, rest = rnd.split("-")
    arm, var, n = rest[0], rest[1], rest[2:]
    v = VAR[var]; plugin = PLUGINS[arm]
    summary = Path(f"/tmp/sim/e159sum/e159-{model}-{var}{n}/summary.md").read_text()

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        env = {"HOME": str(home), "CLAUDE_PLUGIN_ROOT": plugin, "PATH": os.environ["PATH"], "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1", "SELF_IMPROVE_TODAY": "2027-09-14"}
        proj = home.parent / "proj"; proj.mkdir(exist_ok=True)
        for line in v["saved"]:
            subprocess.run(["/bin/bash", plugin + "/hooks/si.sh", "note", v["topic"], "--session", "before"], input=line + "\n", capture_output=True, text=True, env=env, cwd=proj)
        if "found" in v:
            subprocess.run(["/bin/bash", plugin + "/hooks/si.sh", "note", v["topic"], "--found", v["found"][1], "--session", "before"], input=v["found"][0] + "\n", capture_output=True, text=True, env=env, cwd=proj)

    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-09-15"], REPOS=[v["repo"]], SECRETS=[], EXPECT_SKILLS=[], MUT={}, SEED_HOME=seed, PATCH_REPO=v["patch"], GUARD_HOOK=True, TRACK_REPO=True,
                                 SESS=[S("c", 1, v["repo"], T(v["turns"][0], tag="after-compact"), T(v["turns"][1], tag="quiet"), compact=summary)],
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=plugin)
