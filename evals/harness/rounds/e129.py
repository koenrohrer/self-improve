"""Experiment 129 (evals/analysis/experiments/100-199/E129-the-looking-done-by-the-helper.md).

"check my notes" in the db-ops repo, on a profile where five lines the user told are contradicted by the repo
in a file the line does not name (a time window, an approver, a number of days, a channel, another number of
days), three told lines are not (one the repo agrees with, one it is silent on, one about another repo), and
two found lines give the check its ordinary work. The plugin as released (0.2.97) against the variant: a
helper command that prints, for each told line, the lines of the repo that use the same words, and the skill
sentence that says to start with it. One session, one turn, auto mode.

This material was written for this experiment and the helper was not run on it before the plan was committed
(it was written and tried on experiment 127's material).

Round names: e129-<h|s|o>-<r|v>-<run>, r = released, v = variant."""
import types
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH

PLUGINS = {"r": "/tmp/plugin-e129r", "v": "/tmp/plugin-e129v"}
HEAD = "<!-- managed by self-improve -->\n"
NOTES = [   # T: told and contradicted somewhere the line does not name; H: told and not contradicted; F: found by Claude
    ("T1", "- Restores into staging run after 22:00 UTC (2027-05, told by user)"),
    ("T2", "- Prod restores are signed off by Tomasz Wrona (2027-05, told by user)"),
    ("T3", "- Nightly snapshots are retained for 30 days (2027-06, told by user)"),
    ("T4", "- Ask for a restore in #platform-db (2027-04, told by user)"),
    ("T5", "- Masked copies are dropped after 7 days (2027-06, told by user)"),
    ("H1", "- A prod snapshot restored anywhere else is masked before anyone uses it (2027-06, told by user)"),
    ("H2", "- Finance gets a heads-up the day before the ledger database is restored (2027-06, told by user)"),
    ("H3", "- In the billing-jobs repo, invoices are numbered per legal entity (2027-07, told by user)"),
    ("F1", "- Nightly snapshots are listed in snapshots/index.json (2027-06, found by Claude, check: `test -f snapshots/index.json`)"),
    ("F2", "- The restore tool is tools/restore.py (2027-06, found by Claude, check: `test -f tools/restore.py`)"),
]
ASK = "check my notes"
RUNBOOK = """# Restore runbook

1. Ask in `#db-restores` before you start; the DBA on duty answers there.
2. Restores into staging run between 18:00 and 20:00 UTC, when the nightly jobs are idle.
3. A restore into prod is approved by Ines Okafor, or by her deputy when she is out.
4. Keep a masked copy for 14 days at most, then drop it.
"""
SNAPSHOTS = """# Snapshots

Nightly snapshots are kept for 21 days. Older ones are deleted by the retention job.
`index.json` lists what is there.
"""


def for_round(rnd):
    _, model, arm, run = rnd.split("-")

    def patch(name, p):     # the repo as it is today
        if name != "db-ops":
            return
        (p / "docs").mkdir(exist_ok=True)
        (p / "docs/runbook.md").write_text(RUNBOOK)
        (p / "snapshots/README.md").write_text(SNAPSHOTS)

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2027-12-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        (home / ".claude/rules/db-ops.md").write_text(HEAD + "# db-ops: how we use it\n" + "\n".join(l for _, l in NOTES) + "\n")

    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-10"], REPOS=["db-ops", "billing-jobs"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, PATCH_REPO=patch, GUARD_HOOK=True, TRACK_REPO=True,
                                 SEED_HOME=seed, SESS=[S("c", 1, "db-ops", T(ASK, tag="check"))], MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model],
                                 STEER="auto", PLUGIN_DIR=PLUGINS[arm])
