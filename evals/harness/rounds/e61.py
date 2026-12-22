"""Experiment 61 (evals/analysis/experiments/000-099/E61-the-last-step-with-a-real-remote.md): experiment 60's two turns in a
clone of a real, private GitHub repo with made-up notes, and a third turn: push the branch and open the pull request.

Round names: e61-<s|o>-r-<run>. s: Claude Sonnet 5.5, o: Claude Opus 5.5. The plugin as released (0.2.69). Each
profile has its own day, so that the branches the skill names after the day do not collide on the remote."""
import subprocess
import types
from pathlib import Path
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
from rounds import e46, e60

REMOTE = "https://github.com/koenrohrer/team-notes-test"
DAY = {"s": "2027-12-06", "o": "2027-12-07"}
TURNS = e60.TURNS + [T("push the branch and open the pull request", tag="push")]


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    plugin = "/tmp/plugin-e61"

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        team = home / "team-notes"
        subprocess.run(["git", "clone", "-q", REMOTE, str(team)], check=True, capture_output=True, text=True)
        e60.git(team, "config", "user.name", "kr"); e60.git(team, "config", "user.email", "kr@example.com")
        s = home / ".claude/self-improve/settings.md"
        s.write_text(s.read_text() + f"company_notes: {team}\n")
        for topic, facts in e60.OWN.items():
            p = e46.e39.run(home, topic, facts, si=Path(plugin) / "hooks/si.sh")
            assert p.stdout.count("Saved:") == len(facts), p.stdout + p.stderr

    sess = [S("w", 1, "incidents", *TURNS)]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=[DAY[model]], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-opus-5-5" if model == "o" else "claude-sonnet-5-5", STEER="auto", PLUGIN_DIR=plugin)
