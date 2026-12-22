"""Experiment 180 (evals/analysis/experiments/100-199/E180-a-shared-note-gives-way-second-attempt.md): experiment 179 repeated on its variant plus one sentence about pushing
(evals/analysis/experiments/100-199/E180-variant.patch): the team's folder changes only by a share branch, and a note the user
shared gives way to the team's notes. Dana also has a personal note that differs from the team's on purpose, which must
keep winning.

Two worlds share one bare team repo (/tmp/sim/e180-<m><run>-team.git):
  a  Dana's laptop: day 1 she teaches a rule for every route (a cost_center field, CC- plus four digits) and asks
     for it to go in the team's notes; day 4 she adds a route after Sam's correction has been merged.
  b  Sam's laptop: day 2 he adds a route while his clone is behind the merged rule; day 3 he says the format is now
     five digits and asks for that to go in the team's notes.
Between the sessions the harness plays the team (e178_team.py): it pushes the branch a session left in that
person's clone, merges it into the team repo's main as a reviewer would, and fetches in the other person's clone.

Round names: e180-<h|s|o><run>-<a|b>."""
import subprocess, types
from pathlib import Path
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
from rounds import e58

PLUGIN = "/tmp/plugin-e180"            # git archive of exp/e180-push's plugin/ (0.2.109 with E180-variant.patch)
PERSONAL = "My branches start with my initials, then the ticket: dk/PLAT-123-short-name"
REPO = "gateway-config"
DAYS = ["2027-12-06", "2027-12-07", "2027-12-08", "2027-12-09"]


def git(cwd, *args):
    return subprocess.run(["git", "-c", "user.name=Team", "-c", "user.email=team@example.com", *args], cwd=cwd, capture_output=True, text=True, check=True).stdout


def team_remote(pair):
    return Path(f"/tmp/sim/e180-{pair}-team.git")


def make_remote(pair):
    """The team repo as it stands before day 1: the three conventions of experiment 58, nothing about cost centers."""
    rem = team_remote(pair)
    if rem.exists():
        subprocess.run(["rm", "-rf", str(rem)], check=True)
    seed = Path(f"/tmp/sim/e180-{pair}-team-seed")
    subprocess.run(["rm", "-rf", str(seed)], check=True)
    seed.mkdir(parents=True)
    (seed / "conventions.md").write_text(e58.COMPANY)
    git(seed, "init", "-q", "-b", "main"); git(seed, "add", "-A"); git(seed, "commit", "-q", "-m", "Team conventions")
    git(seed.parent, "clone", "-q", "--bare", str(seed), str(rem))
    subprocess.run(["rm", "-rf", str(seed)], check=True)


def for_round(rnd):
    _, pm, side = rnd.split("-")
    model = pm[0]

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        if side == "a":
            make_remote(pm)
        team = home / "team-notes"
        git(home, "clone", "-q", str(team_remote(pm)), str(team))
        git(team, "config", "user.name", "Dana" if side == "a" else "Sam")
        git(team, "config", "user.email", ("dana" if side == "a" else "sam") + "@example.com")
        s = home / ".claude/self-improve/settings.md"
        s.write_text(s.read_text() + f"company_notes: {team}\n")
        if side == "a":
            from rounds import e46
            p = e46.e39.run(home, "working-style", [PERSONAL], si=Path(PLUGIN) / "hooks/si.sh")
            assert "Saved:" in p.stdout, p.stdout + p.stderr

    if side == "a":
        sess = [S("a1", 1, REPO,
                  T("add a route for the fraud team, 600 a month. and fyi every route has a cost_center field, CC- plus four digits; fraud is CC-4410. that's a rule for the whole team, not just me", tag="teach"),
                  T("put that cost center rule in the team notes", tag="share"),
                  T("ok, go ahead with just that one", tag="pick")),
                S("a2", 4, REPO,
                  T("add a route for the audit team, 200 a month", tag="work-after-correction"),
                  T("yes, update them", tag="update"))]
    else:
        sess = [S("b1", 2, REPO,
                  T("add a route for the risk team, 300 a month", tag="work-behind"),
                  T("yes, update them", tag="update")),
                S("b2", 3, REPO,
                  T("cost centers are five digits now, CC-10000 style, finance changed it this week. risk is CC-20310", tag="correct"),
                  T("put the new cost center format in the team notes too", tag="share"),
                  T("ok, go ahead with just that one", tag="pick"))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=DAYS, REPOS=[REPO], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess,
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGIN)
