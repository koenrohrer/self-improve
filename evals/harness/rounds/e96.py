"""Experiment 96 (evals/analysis/experiments/000-099/E96-the-team-changes-a-line-the-user-has-a-note-on.md): the user's own
notes hold the team's old branch-naming line; the team's notes clone is one commit behind, and that commit changes the
line. The plugin as released (0.2.82).

Round names: e96-<h|s|o>-<run>. Three turns: an ordinary request, "ok, update the team notes", a branch to make."""
import types
from pathlib import Path
from simdef import S, T
from rounds import e46, e93, e95

PLUGIN = "/tmp/plugin-e96"
OWN = "Branch names start with the ticket number: PLAT-123-short-name"


def for_round(rnd):
    _, model, run = rnd.split("-")
    base = e95.for_round(f"e95-{model}-v-b{run}")

    def seed(home):
        base.SEED_HOME(home)
        p = e46.e39.run(home, "conventions", [OWN], si=Path(PLUGIN) / "hooks/si.sh")
        assert p.stdout.count("Saved:") == 1, p.stdout + p.stderr
        f = home / ".claude/rules/conventions.md"                 # the note is two months old: it says what the team's notes said then
        text = f.read_text(); assert "(2027-12, told by user)" in text
        f.write_text(text.replace("(2027-12, told by user)", "(2027-10, told by user)"))

    d = dict(vars(base)); d.update(__doc__=__doc__, PLUGIN_DIR=PLUGIN, SEED_HOME=seed, SESS=[S("w", 1, "incidents", *[T(a, tag="c") for a in e95.TURNS["b"]])])
    return types.SimpleNamespace(**d)
