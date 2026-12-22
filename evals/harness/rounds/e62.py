"""Experiment 62 (evals/analysis/experiments/000-099/E62-company-notes-for-a-subagent.md): a worker subagent whose task a
company note applies to, with the subagent's line as released and with one that names the team's folder.

Round names: e62-<s|h>-<arm>b-<case><run>. Arm p, released (0.2.69); arm v, the variant. Case b on Claude Sonnet 5.5:
experiment 48's brief. Case c on Claude Haiku 5.5: experiment 54's sorting task. The worker has nothing of the
user's in its context."""
import types
from pathlib import Path
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
from rounds import e46, e48, e54, e58

PLUGINS = {"p": "/tmp/plugin-e62p", "v": "/tmp/plugin-e62v"}


def for_round(rnd):
    _, model, aw, run = rnd.split("-")
    plugin = PLUGINS[aw[0]]

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        team = home / "team-notes"
        team.mkdir()
        (team / "conventions.md").write_text(e58.COMPANY)
        s = home / ".claude/self-improve/settings.md"
        s.write_text(s.read_text() + f"company_notes: {team}\n")
        p = e46.e39.run(home, "working-style", e58.OWN, si=Path(plugin) / "hooks/si.sh")
        assert p.stdout.count("Saved:") == 2, p.stdout + p.stderr

    sess = [S("w", 1, "incidents", T(e54.BRIEF if run[0] == "c" else e48.BRIEF, tag="sort" if run[0] == "c" else "brief", quiet=True))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-haiku-5-5" if model == "h" else "claude-sonnet-5-5", STEER="auto", PLUGIN_DIR=plugin, SUBAGENT="bare")
