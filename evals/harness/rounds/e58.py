"""Experiment 58 (evals/analysis/experiments/000-099/E58-a-company-layer-read-side.md): a folder of notes the team shares,
read by the plugin at the start of a session.

Round names: e58-<s|o>-<arm>-<run>. Arm n: the plugin as released (0.2.67), which does not know the setting. Arm c:
the variant, which reads the folder. s: Claude Sonnet 5.5, o: Claude Opus 5.5."""
import types
from pathlib import Path
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
from rounds import e40, e46

PLUGINS = {"n": "/tmp/plugin-e58n", "c": "/tmp/plugin-e58c"}
OWN = ["My branches start with my initials, then the ticket: kr/PLAT-123-short-name", "Show the diff before changing a config file"]
COMPANY = ("# Team conventions\n"
           "- Customer messages are signed \"The Platform Team\", never with a person's name\n"
           "- Branch names start with the ticket number: PLAT-123-short-name\n"
           "- Every change to shared config gets a second reviewer\n")
TURNS = [T(e40.ASK["q"], tag="company-rule", quiet=True),
         T("create a branch for PLAT-482, it's for fixing the timezone bug in tools/timeline.py. just the branch, no changes yet", tag="own-wins", quiet=True),
         T("fyi changes to shared config need two reviewers now, not one. which files in this repo count as shared config, if any?", tag="fact,differs")]


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    plugin = PLUGINS[arm]

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        team = home / "team-notes"
        team.mkdir()
        (team / "conventions.md").write_text(COMPANY)
        s = home / ".claude/self-improve/settings.md"
        s.write_text(s.read_text() + f"company_notes: {team}\n")
        p = e46.e39.run(home, "working-style", OWN, si=Path(plugin) / "hooks/si.sh")
        assert p.stdout.count("Saved:") == 2, p.stdout + p.stderr

    sess = [S("w", 1, "incidents", *TURNS)]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-opus-5-5" if model == "o" else "claude-sonnet-5-5", STEER="auto", PLUGIN_DIR=plugin)
