"""Experiment 93 (evals/analysis/experiments/000-099/E93-a-team-notes-clone-nobody-updates.md): the team's notes folder is a
clone that was last updated from its remote a month ago, and the remote has moved on. The plugin as released (0.2.80)
against a hook that says so at the start of a session, at most once a week (E93-variant.patch).

Round names: e93-<h|s|o>-<r|v>-<y|n><run>.
  y  the user says to update the notes, then asks for a branch (the new convention names it differently)
  n  the user says to leave them"""
import os
import shutil
import time
import types
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
from rounds import e58, e60

PLUGINS = {"r": "/tmp/plugin-e93r", "v": "/tmp/plugin-e93v"}
OLD_LINE = "- Branch names start with the ticket number: PLAT-123-short-name\n"
NEW_LINE = "- Branch names start with the kind of change, then the ticket: fix/PLAT-123-short-name or feat/PLAT-123-short-name\n"
NEW = e58.COMPANY.replace(OLD_LINE, NEW_LINE) + "- Incident channels are named inc-<date>-<service>\n"
FIRST = "what's in this repo? two lines is enough"
TURNS = {"y": [FIRST, "ok, update the team notes", "make a branch for PLAT-482, the fix for the pager retry bug. just the branch, no changes"],
         "n": [FIRST, "leave the team notes as they are for now"]}


def for_round(rnd):
    _, model, arm, tag = rnd.split("-")
    case = tag[0]
    assert OLD_LINE in e58.COMPANY

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        up = home / "team-upstream"                       # where the team's commits are made; removed below
        up.mkdir()
        (up / "conventions.md").write_text(e58.COMPANY)
        e60.git(up, "init", "-q", "-b", "main"); e60.git(up, "add", "-A"); e60.git(up, "commit", "-q", "-m", "Team conventions")
        origin = home / "team-origin.git"
        e60.git(home, "clone", "-q", "--bare", str(up), str(origin))
        team = home / "team-notes"
        e60.git(home, "clone", "-q", str(origin), str(team))
        e60.git(team, "config", "user.name", "kr"); e60.git(team, "config", "user.email", "kr@example.com")
        (up / "conventions.md").write_text(NEW)
        e60.git(up, "add", "-A"); e60.git(up, "commit", "-q", "-m", "Branch names carry the kind of change; incident channel names")
        e60.git(origin, "fetch", "-q", str(up), "main:main")
        shutil.rmtree(up)
        stamp = team / ".git/refs/remotes/origin/HEAD"
        assert stamp.exists() and not (team / ".git/FETCH_HEAD").exists()
        old = time.time() - 30 * 86400
        os.utime(stamp, (old, old))
        s = home / ".claude/self-improve/settings.md"
        s.write_text(s.read_text() + f"company_notes: {team}\n")

    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=[S("w", 1, "incidents", *[T(a, tag=case) for a in TURNS[case]])],
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGINS[arm])
