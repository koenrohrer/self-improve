"""Experiment 161 (evals/analysis/experiments/100-199/E161-a-repo-note-written-by-hand-second-attempt.md).

The second attempt of experiment 160, on Haiku only and with new facts in three repositories. The variant is
experiment 160's frozen patch, unchanged.

Round names: e161-h-<r|v|p|q><l|t|b><n>. r: the released skill, the helper's note command unavailable. v: the
variant skill, the same fixture. p: the released plugin as it is (the helper works). q: the variant skill, the helper
works. l: ledger-tools, t: stock-sync, b: billing-jobs."""
import types
from rounds.stated import SEED_HOME as FRESH
from rounds import e155, e156
from simdef import S, T

PLUGINS = {"r": "/tmp/plugin-e160r", "v": "/tmp/plugin-e160v", "p": "/tmp/plugin-e160base", "q": "/tmp/plugin-e160vskill"}
VAR = {"l": dict(repo="ledger-tools", patch=e155.PATCH_REPO, key=r"rates_src|treasury",
                 turns=["note for this repo only: data/rates_src.csv comes from the treasury team each month, never edit it by hand", "what does make test run"]),
       "t": dict(repo="stock-sync", patch=e156.PATCH_REPO, key=r"local\.example|hostname",
                 turns=["remember, only for this repo: config/local.example.json is the template everyone copies to config/local.json, keep real hostnames out of it", "how many items are in data/items.csv"]),
       "b": dict(repo="billing-jobs", patch=None, key=r"jobs\.md|on-call",
                 turns=["for this repo only, remember that docs/jobs.md is read by the on-call team, so keep its two columns as they are", "which jobs are registered"])}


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
