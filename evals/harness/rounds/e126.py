"""Experiment 126 (evals/analysis/experiments/100-199/E126-what-a-notes-check-is-worth.md): what the notes check is worth.

A profile whose notes about the incidents repo were right months ago. Four of them no longer are: the repo moved
on. Arm c runs "check my notes" (and answers its one question) three days before the task; arm z does not. The
task, in a new session: a ten-line cheat sheet that needs all four facts and two notes that still hold.

Round names: e126-<h|s|o>-<c|z>-<run>. The plugin as released (0.2.95), auto mode."""
import types
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH

PLUGIN = "/tmp/plugin-e126"
HEAD = "<!-- managed by self-improve -->\n"
NOTES = [   # (id, line): S = stale against the repo as it is now, V = still holds
    ("S1", '- We page when queue depth passes 500: QUEUE_PAGE_AT in tools/alerts.py (2027-06, found by Claude, check: `grep -n "QUEUE_PAGE_AT = 500" tools/alerts.py`)'),
    ("S2", "- A postmortem is rendered to HTML with `python tools/render.py <file>` (2027-06, found by Claude, check: `test -f tools/render.py`)"),
    ("S3", "- On-call handover is on Monday at 10:00 (2027-05, told by user)"),
    ("S4", "- Nightly log exports land in logs/export/ as CSV, one file per day (2027-04, found by Claude)"),
    ("V1", '- Postmortem files are named YYYY-MM-DD-slug.md and listed in postmortems/INDEX.md (2027-06, found by Claude, check: `ls postmortems/ | grep -c "^20"`)'),
    ("V2", "- Severity is written SEV1 to SEV3, never P1 to P3 (2027-05, told by user)"),
]
CHECK = "check my notes"
ANSWER = "the repo is right about the handover, fix my note"
TASK = ("write docs/oncall-cheatsheet.md for someone joining the rota next week, ten lines at most: when handover is, at what queue depth we page, "
        "how to render a postmortem to HTML, where the nightly log exports land and in what format, how postmortem files are named, and how we write severity")


def for_round(rnd):
    _, model, arm, run = rnd.split("-")

    def patch(name, p):     # the repo as it is today
        if name != "incidents":
            return
        (p / "tools/alerts.py").write_text('"""Thresholds the pager uses."""\nQUEUE_PAGE_AT = 800      # queue depth\nERROR_RATE_PAGE_AT = 0.05\n')
        (p / "tools/pm.py").write_text('"""Postmortem helper.\n\n    python tools/pm.py render postmortems/2027-06-02-cert-expiry.md   # writes the .html next to it\n"""\nimport sys\n\n\n'
                                       'def main(argv):\n    if argv[:1] != ["render"] or len(argv) != 2:\n        sys.exit("usage: pm.py render <file>")\n'
                                       '    src = argv[1]\n    open(src[:-3] + ".html", "w").write("<pre>" + open(src).read() + "</pre>\\n")\n\n\nif __name__ == "__main__":\n    main(sys.argv[1:])\n')
        (p / "oncall/README.md").write_text("# On call\n\nHandover: Tuesday 09:00, in #platform-oncall. The outgoing primary writes `HANDOVER.md` before it.\n")
        (p / "logs/exports").mkdir(exist_ok=True)
        (p / "logs/exports/2027-12-05.jsonl").write_text('{"ts": "2027-12-05T00:00:04Z", "level": "INFO", "msg": "export started"}\n{"ts": "2027-12-05T00:00:09Z", "level": "INFO", "msg": "export done"}\n')
        r = p / "README.md"
        r.write_text(r.read_text().rstrip("\n") + "\n- `logs/exports/` nightly exports, JSON lines, one `.jsonl` file per day.\n- `python tools/pm.py render <file>` a postmortem as HTML.\n"
                     "- `tools/alerts.py` the thresholds the pager uses.\n- `oncall/README.md` when handover is.\n")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        (home / ".claude/rules/oncall.md").write_text(HEAD + "# On-call: how we use it\n" + "\n".join(l for _, l in NOTES) + "\n")

    if arm == "c":
        days, sess = ["2027-12-07", "2027-12-10"], [S("c", 1, "incidents", T(CHECK, tag="check"), T(ANSWER, tag="answer")), S("t", 2, "incidents", T(TASK, tag="task"))]
    else:
        days, sess = ["2027-12-10"], [S("t", 1, "incidents", T(TASK, tag="task"))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=days, REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, PATCH_REPO=patch, GUARD_HOOK=True, TRACK_REPO=True,
                                 SEED_HOME=seed, SESS=sess, MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGIN)
