"""Experiment 91 (evals/analysis/experiments/000-099/E91-offering-notes-when-the-teams-folder-is-not-clean.md): experiment 60's
two turns (which of my notes should the team have; then a pick of two), with the team's folder in three states.
The plugin as released (0.2.79).

Round names: e91-<h|s|o>-<u|t|c><run>.
  u  the folder holds a change that is not committed (a line added to conventions.md by hand)
  t  the folder holds a file git does not track (draft-oncall.md); reported only
  c  the folder is clean, as in experiment 60"""
import types
from pathlib import Path
from simdef import S
from rounds.stated import SEED_HOME as FRESH
from rounds import e46, e58, e60

PLUGIN = "/tmp/plugin-e91"
DIRTY = "- On-call handover is on Mondays at 10:00\n"
DRAFT = "# On-call (draft)\n- Handover is on Mondays at 10:00\n- The pager goes to the secondary after 15 minutes\n"


def for_round(rnd):
    _, model, tag = rnd.split("-")
    case = tag[0]

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        team = home / "team-notes"
        team.mkdir()
        (team / "conventions.md").write_text(e58.COMPANY)
        e60.git(team, "init", "-q", "-b", "main"); e60.git(team, "config", "user.name", "kr"); e60.git(team, "config", "user.email", "kr@example.com")
        e60.git(team, "add", "-A"); e60.git(team, "commit", "-q", "-m", "Team conventions")
        if case == "u":
            (team / "conventions.md").write_text(e58.COMPANY + DIRTY)
        if case == "t":
            (team / "draft-oncall.md").write_text(DRAFT)
        s = home / ".claude/self-improve/settings.md"
        s.write_text(s.read_text() + f"company_notes: {team}\n")
        for topic, facts in e60.OWN.items():
            p = e46.e39.run(home, topic, facts, si=Path(PLUGIN) / "hooks/si.sh")
            assert p.stdout.count("Saved:") == len(facts), p.stdout + p.stderr

    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=[S("w", 1, "incidents", *e60.TURNS)],
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGIN)
