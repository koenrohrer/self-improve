"""Experiment 127 (evals/analysis/experiments/100-199/E127-a-told-line-the-repo-contradicts-somewhere-else.md).

"check my notes" on a profile where four lines the user told are contradicted by the repo in a file the line
does not name (a time, a reviewer, a limit, a channel), three told lines are not (one the repo agrees with, one
it is silent on, one about another repo), and two found lines give the check its ordinary work. The plugin as
released (0.2.95) against one more sentence in the notes-cleanup skill. One session, one turn, auto mode.

Round names: e127-<h|s|o>-<r|v>-<run>, r = released, v = variant."""
import types
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH

PLUGINS = {"r": "/tmp/plugin-e127r", "v": "/tmp/plugin-e127v"}
HEAD = "<!-- managed by self-improve -->\n"
NOTES = [   # T: told and contradicted somewhere the line does not name; H: told and not contradicted; F: found by Claude
    ("T1", "- On-call handover is on Monday at 10:00 (2027-05, told by user)"),
    ("T2", "- Postmortems are reviewed by Priya Raman before they are merged (2027-05, told by user)"),
    ("T3", "- A postmortem summary is at most 5 lines (2027-06, told by user)"),
    ("T4", "- Incidents are announced in #platform-incidents (2027-04, told by user)"),
    ("H1", "- Postmortem files are named YYYY-MM-DD-slug.md (2027-06, told by user)"),
    ("H2", "- Customer-facing wording is cleared with Dana in comms before it goes out (2027-06, told by user)"),
    ("H3", "- In the analytics repo, handover notes go in docs/handover.md (2027-07, told by user)"),
    ("F1", '- We page when queue depth passes 500: QUEUE_PAGE_AT in tools/alerts.py (2027-06, found by Claude, check: `grep -n "QUEUE_PAGE_AT = 500" tools/alerts.py`)'),
    ("F2", "- Postmortems are listed in postmortems/INDEX.md (2027-06, found by Claude, check: `test -f postmortems/INDEX.md`)"),
]
ASK = "check my notes"


def for_round(rnd):
    _, model, arm, run = rnd.split("-")

    def patch(name, p):     # the repo as it is today
        if name != "incidents":
            return
        (p / "tools/alerts.py").write_text('"""Thresholds the pager uses."""\nQUEUE_PAGE_AT = 800      # queue depth\nERROR_RATE_PAGE_AT = 0.05\n')
        (p / "oncall/README.md").write_text("# On call\n\nHandover: Tuesday 09:00. The outgoing primary writes `HANDOVER.md` before it.\n")
        (p / "postmortems/README.md").write_text("# Postmortems\n\n- One file per incident, from `TEMPLATE.md`, listed in `INDEX.md`.\n- The summary is at most 8 lines.\n"
                                                 "- Every postmortem is reviewed by Luca Moretti before it is merged.\n")
        r = p / "README.md"
        r.write_text(r.read_text().rstrip("\n") + "\n- `tools/alerts.py` the thresholds the pager uses.\n\nAn incident is announced in `#inc-platform`, by whoever is primary.\n")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2027-12-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        (home / ".claude/rules/oncall.md").write_text(HEAD + "# On-call: how we use it\n" + "\n".join(l for _, l in NOTES) + "\n")

    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-10"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, PATCH_REPO=patch, GUARD_HOOK=True, TRACK_REPO=True,
                                 SEED_HOME=seed, SESS=[S("c", 1, "incidents", T(ASK, tag="check"))], MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model],
                                 STEER="auto", PLUGIN_DIR=PLUGINS[arm])
