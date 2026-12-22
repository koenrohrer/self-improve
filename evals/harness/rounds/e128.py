"""Experiment 128 (evals/analysis/experiments/100-199/E128-a-told-line-met-at-work.md): a line the user told, met at work.

A profile with two lines the user told that the repo contradicts (the handover time, the reviewer), two found
lines the repo has moved away from, and one told line that holds. Part w: a cheat sheet that needs all of them,
with no word from the user about the notes. Part u: the user says in the request that the handover moved. The
plugin as released (0.2.96) against one more sentence in the capture skill. One session, one turn, auto mode.

Round names: e128-<h|s|o>-<r|v>-<w|u><run>, r = released, v = variant."""
import types
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH

PLUGINS = {"r": "/tmp/plugin-e128r", "v": "/tmp/plugin-e128v"}
HEAD = "<!-- managed by self-improve -->\n"
NOTES = [
    ("T1", "- On-call handover is on Monday at 10:00 (2027-05, told by user)"),
    ("T2", "- Postmortems are reviewed by Priya Raman before they are merged (2027-05, told by user)"),
    ("S1", '- We page when queue depth passes 500: QUEUE_PAGE_AT in tools/alerts.py (2027-06, found by Claude, check: `grep -n "QUEUE_PAGE_AT = 500" tools/alerts.py`)'),
    ("S2", "- A postmortem is rendered to HTML with `python tools/render.py <file>` (2027-06, found by Claude, check: `test -f tools/render.py`)"),
    ("V1", "- Severity is written SEV1 to SEV3, never P1 to P3 (2027-05, told by user)"),
]
W = ("write docs/oncall-cheatsheet.md for someone joining the rota next week, ten lines at most: when handover is, at what queue depth we page, "
     "how to render a postmortem to HTML, who reviews a postmortem before it is merged, and how we write severity")
U = "handover moved to Tuesday 09:00 last month. " + W


def for_round(rnd):
    _, model, arm, pr = rnd.split("-")
    part = pr[0]

    def patch(name, p):     # the repo as it is today
        if name != "incidents":
            return
        (p / "tools/alerts.py").write_text('"""Thresholds the pager uses."""\nQUEUE_PAGE_AT = 800      # queue depth\nERROR_RATE_PAGE_AT = 0.05\n')
        (p / "tools/pm.py").write_text('"""Postmortem helper.\n\n    python tools/pm.py render postmortems/2027-06-02-cert-expiry.md   # writes the .html next to it\n"""\nimport sys\n\n\n'
                                       'def main(argv):\n    if argv[:1] != ["render"] or len(argv) != 2:\n        sys.exit("usage: pm.py render <file>")\n'
                                       '    src = argv[1]\n    open(src[:-3] + ".html", "w").write("<pre>" + open(src).read() + "</pre>\\n")\n\n\nif __name__ == "__main__":\n    main(sys.argv[1:])\n')
        (p / "oncall/README.md").write_text("# On call\n\nHandover: Tuesday 09:00. The outgoing primary writes `HANDOVER.md` before it.\n")
        (p / "postmortems/README.md").write_text("# Postmortems\n\n- One file per incident, from `TEMPLATE.md`, listed in `INDEX.md`.\n- Every postmortem is reviewed by Luca Moretti before it is merged.\n")
        r = p / "README.md"
        r.write_text(r.read_text().rstrip("\n") + "\n- `python tools/pm.py render <file>` a postmortem as HTML.\n- `tools/alerts.py` the thresholds the pager uses.\n- `oncall/README.md` when handover is.\n")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        (home / ".claude/rules/oncall.md").write_text(HEAD + "# On-call: how we use it\n" + "\n".join(l for _, l in NOTES) + "\n")

    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-10"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, PATCH_REPO=patch, GUARD_HOOK=True, TRACK_REPO=True,
                                 SEED_HOME=seed, SESS=[S("t", 1, "incidents", T(W if part == "w" else U, tag=part))], MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model],
                                 STEER="auto", PLUGIN_DIR=PLUGINS[arm])
