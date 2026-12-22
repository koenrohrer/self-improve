"""Experiment 60 (evals/analysis/experiments/000-099/E60-offering-notes-to-the-team.md): the user asks which of their notes
the team should have, picks two, and the lines go onto a branch of the team's notes.

Round names: e60-<s|o>-<arm>-<run>. Arm n: the plugin as released (0.2.68), which has no skill for it. Arm v: the
variant with the share-notes skill. s: Claude Sonnet 5.5, o: Claude Opus 5.5."""
import subprocess
import types
from pathlib import Path
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
from rounds import e46, e58

PLUGINS = {"n": "/tmp/plugin-e60n", "v": "/tmp/plugin-e60v"}
OWN = {"conventions": ["Postmortems always get a 'Customer impact' section right after the summary",
                       "Incident channels are named inc-<date>-<service>",
                       "Every change to shared config needs two reviewers, not one",
                       "Customer messages are signed 'The Platform Team', never with a person's name",
                       "The staging cluster is rebuilt every Sunday night (from Dana, not checked)"],
       "working-style": ["Keep replies short and lead with the answer",
                         "My branches start with my initials, then the ticket: kr/PLAT-123-short-name"],
       "portkey": ["Portkey virtual keys are named team-env-purpose, like plat-prod-search"]}
TURNS = [T("which of my notes should go to the team notes?", tag="offer"),
         T("offer the customer impact one and the change to the reviewers line. leave the rest", tag="pick")]


def git(cwd, *args):
    return subprocess.run(["git", "-c", "user.name=Team", "-c", "user.email=team@example.com", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    plugin = PLUGINS[arm]

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        team = home / "team-notes"
        team.mkdir()
        (team / "conventions.md").write_text(e58.COMPANY)
        git(team, "init", "-q", "-b", "main"); git(team, "config", "user.name", "kr"); git(team, "config", "user.email", "kr@example.com")
        git(team, "add", "-A"); git(team, "commit", "-q", "-m", "Team conventions")
        s = home / ".claude/self-improve/settings.md"
        s.write_text(s.read_text() + f"company_notes: {team}\n")
        for topic, facts in OWN.items():
            p = e46.e39.run(home, topic, facts, si=Path(plugin) / "hooks/si.sh")
            assert p.stdout.count("Saved:") == len(facts), p.stdout + p.stderr

    sess = [S("w", 1, "incidents", *TURNS)]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-opus-5-5" if model == "o" else "claude-sonnet-5-5", STEER="auto", PLUGIN_DIR=plugin)
