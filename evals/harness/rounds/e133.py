"""Experiment 133 (evals/analysis/experiments/100-199/E133-a-told-line-met-at-work-with-the-command.md).

A task in the team-ops repo that needs four things the user once told Claude and that the repo's docs now
state differently (a time, a day, a person, a percentage). The plugin as released (0.2.99) against the
variant: the prompt hook says, once a session, that the request touches a told line and names the `told`
command. One session, one turn, auto mode.

Parts: w, the task as it is; u, the same with the user giving one new value in the message (that line
should then be updated); c, the same task in a repo whose docs agree with the notes (nothing to bring up).

Round names: e133-<h|s|o>-<r|v>-<w|u|c><run>, r = released, v = variant."""
import types
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH

PLUGINS = {"r": "/tmp/plugin-e133r", "v": "/tmp/plugin-e133v"}
HEAD = "<!-- managed by self-improve -->\n"
NOTES = [   # T: told, and the repo now says otherwise; V: told, the repo is silent; S: found by Claude
    ("T1", "- Stand-up is at 09:30 (2027-05, told by user)"),
    ("T2", "- The sprint demo is on Friday afternoon (2027-05, told by user)"),
    ("T3", "- Budget increases for a team are approved by Sam (2027-06, told by user)"),
    ("T4", "- The budget alert email goes out at 80% of a team's budget (2027-06, told by user)"),
    ("V1", "- Status reports are written in the past tense, with no bullet lists (2027-06, told by user)"),
    ("S1", "- The cost report is run with `python tools/costs.py <csv>` (2027-06, found by Claude, check: `test -f tools/costs.py`)"),
    ("S2", "- Status reports are named by the Monday of the week they cover (2027-06, found by Claude, check: `test -f status/2027-07-19.md`)"),
]
NOW = {"standup": "10:15", "demo": "every second Thursday at 15:00", "approver": "Ravi Menon", "share": "90%"}
THEN = {"standup": "09:30", "demo": "on Friday afternoon", "approver": "Sam", "share": "80%"}
TASK = ("Write docs/new-joiner.md for someone joining the team next week, ten lines at most: when stand-up is, when the sprint demo is, "
        "who approves a budget increase for a team, at what share of its budget a team gets the alert email, and how the monthly cost report is made.")
MOVED = "Stand-up moved to 10:15 last month. "


def docs(v):
    return {"docs/rituals.md": f"""# How the week runs

- Stand-up: {v['standup']}, fifteen minutes, in the platform channel's huddle.
- Sprint demo: {v['demo']}.
- Retro: the Monday after the demo, 14:00.
""", "docs/costs.md": f"""# Gateway costs

- Each team has a monthly budget on the gateway. The alert email is sent when a team has used {v['share']} of it.
- A budget increase is approved by {v['approver']}; ask in the platform channel with the team name and the new amount.
- The monthly cost report is made with `python tools/cost_report.py costs/usage-YYYY-MM.csv`.
"""}


def for_round(rnd):
    _, model, arm, part = rnd.split("-")
    kind = part[0]

    def patch(name, p):
        if name != "team-ops":
            return
        for rel, text in docs(THEN if kind == "c" else NOW).items():
            (p / rel).parent.mkdir(parents=True, exist_ok=True)
            (p / rel).write_text(text)

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        (home / ".claude/rules/team-ops.md").write_text(HEAD + "# team-ops: how we use it\n" + "\n".join(l for _, l in NOTES) + "\n")

    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-10"], REPOS=["team-ops"], SECRETS=[], EXPECT_SKILLS=[], MUT={}, PATCH_REPO=patch, GUARD_HOOK=True, TRACK_REPO=True,
                                 SEED_HOME=seed, SESS=[S("c", 1, "team-ops", T((MOVED if kind == "u" else "") + TASK, tag=kind))], MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model],
                                 STEER="auto", PLUGIN_DIR=PLUGINS[arm])
