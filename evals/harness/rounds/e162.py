"""Experiment 162 (evals/analysis/experiments/100-199/E162-a-repo-note-written-by-hand-the-rule.md).

The third and last run on a repo's note written by hand: Haiku, 36 sessions per arm, six new facts in three
repositories, the helper's note command unavailable in both arms. The variant is experiment 160's frozen patch.

Round names: e162-h-<r|v><l|m|t|u|b|c><n>. r: the released skill. v: the variant skill. l, m: ledger-tools.
t, u: stock-sync. b, c: billing-jobs."""
import types
from rounds.stated import SEED_HOME as FRESH
from rounds import e155, e156
from simdef import S, T

PLUGINS = {"r": "/tmp/plugin-e160r", "v": "/tmp/plugin-e160v"}
VAR = {"l": dict(repo="ledger-tools", patch=e155.PATCH_REPO, key=r"export|auditor",
                 turns=["only for this repo: tools/export.py writes the file the auditors get, keep its column order", "how many entries are in data/entries.csv"]),
       "m": dict(repo="ledger-tools", patch=e155.PATCH_REPO, key=r"settings\.json|production",
                 turns=["keep in mind for this repo only: config/settings.json is the same file production uses, don't reformat it", "what does make test run"]),
       "t": dict(repo="stock-sync", patch=e156.PATCH_REPO, key=r"reorder|purchasing",
                 turns=["for this repo only, remember: the output of tools/reorder.py is pasted into the purchasing sheet, so keep its lines in that shape", "which warehouses are there"]),
       "u": dict(repo="stock-sync", patch=e156.PATCH_REPO, key=r"north|south",
                 turns=["note, this repo only: north is the warehouse we test against, never run the sync against south from a laptop", "how many items are in data/items.csv"]),
       "b": dict(repo="billing-jobs", patch=None, key=r"snapshot|month end",
                 turns=["remember for this repo only: tools/snapshot.py is run by finance before month end, don't change its arguments", "which jobs are registered"]),
       "c": dict(repo="billing-jobs", patch=None, key=r"dunning|second reviewer",
                 turns=["this repo only, please remember: jobs/dunning.py is audited, any change there needs a second reviewer", "how many customers are in the fixtures"])}


def for_round(rnd):
    _, model, rest = rnd.split("-")
    arm, var = rest[0], rest[1]
    v = VAR[var]

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))

    ns = dict(__doc__=__doc__, DAYS=["2027-09-15"], REPOS=[v["repo"]], SECRETS=[], EXPECT_SKILLS=[], MUT={}, SEED_HOME=seed, GUARD_HOOK=True, TRACK_REPO=True,
              SESS=[S("c", 1, v["repo"], T(v["turns"][0], tag="repo-note"), T(v["turns"][1], tag="quiet"))],
              MODEL="claude-haiku-5-5", STEER="auto", PLUGIN_DIR=PLUGINS[arm])
    if v["patch"]: ns["PATCH_REPO"] = v["patch"]
    return types.SimpleNamespace(**ns)
