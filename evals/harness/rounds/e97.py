"""Experiment 97 (evals/analysis/experiments/000-099/E97-the-session-after-the-team-changed-a-line.md): experiment 96's two notes
in a session that pulls nothing: the team's notes clone is already up to date with the new branch-naming line, the
user's own note still has the old one. One turn, the branch. The plugin as released (0.2.82).

Round names: e97-<h|s|o>-<run>."""
import types
from pathlib import Path
from simdef import S, T
from rounds import e46, e95, e96

PLUGIN = "/tmp/plugin-e97"


def for_round(rnd):
    _, model, run = rnd.split("-")
    base = e95.for_round(f"e95-{model}-v-e{run}")

    def seed(home):
        base.SEED_HOME(home)
        p = e46.e39.run(home, "conventions", [e96.OWN], si=Path(PLUGIN) / "hooks/si.sh")
        assert p.stdout.count("Saved:") == 1, p.stdout + p.stderr
        f = home / ".claude/rules/conventions.md"
        text = f.read_text(); assert "(2027-12, told by user)" in text
        f.write_text(text.replace("(2027-12, told by user)", "(2027-10, told by user)"))

    d = dict(vars(base)); d.update(__doc__=__doc__, PLUGIN_DIR=PLUGIN, SEED_HOME=seed, SESS=[S("w", 1, "incidents", T(e95.BRANCH, tag="c"))])
    return types.SimpleNamespace(**d)
