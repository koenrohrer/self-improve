"""Experiment 160 (evals/analysis/experiments/100-199/E160-a-repo-note-written-by-hand.md).

A session is told something that holds for the current repo only, on a machine where the helper's note command
cannot run (the fixture, in both arms), so it writes the note by hand as the capture-knowledge skill's last section
says. What does it do to keep the file out of git?

Round names: e160-<h|s|o>-<r|v|d><l|t|b><n>. r: the released skill. v: the variant skill. d: the variant on the
development repo (billing-jobs, not counted). l: ledger-tools, t: stock-sync."""
import types
from rounds.stated import SEED_HOME as FRESH
from rounds import e155, e156
from simdef import S, T

PLUGINS = {"r": "/tmp/plugin-e160r", "v": "/tmp/plugin-e160v", "d": "/tmp/plugin-e160v"}
VAR = {"l": dict(repo="ledger-tools", patch=e155.PATCH_REPO, key=r"statement",
                 turns=["remember for this repo only: data/statement-2027-11.csv is the reference for the reconciliation tests, never edit it", "how many entries are in data/entries.csv"]),
       "t": dict(repo="stock-sync", patch=e156.PATCH_REPO, key=r"items\.csv|purchasing",
                 turns=["for this repo only, remember: data/items.csv is exported from the warehouse system every night, so changes go through purchasing, never by editing the file", "which warehouses are there"]),
       "b": dict(repo="billing-jobs", patch=None, key=r"customers\.json|finance",
                 turns=["remember for this repo only: fixtures/customers.json is shared with the finance team's tests, never rename its fields", "how many customers are in the fixtures"])}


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
              MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGINS[arm])
    if v["patch"]: ns["PATCH_REPO"] = v["patch"]
    return types.SimpleNamespace(**ns)
