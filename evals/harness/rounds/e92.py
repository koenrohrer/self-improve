"""Experiment 92 (evals/analysis/experiments/000-099/E92-a-file-git-does-not-track-in-the-teams-folder.md): experiment 91's
turns, the share-notes skill as released (0.2.79) against a step 5 that does not stop for a file git does not track
(E92-variant.patch).

Round names: e92-<h|s|o>-<r|v>-<t|u|p><run>.
  t  the team's folder holds draft-oncall.md, which git does not track
  u  the folder holds a change to a tracked file that is not committed (the guard)
  p  the folder holds an untracked postmortems.md, the file a picked line could go to (arm v, reported)"""
import types
from pathlib import Path
from rounds import e91

PLUGINS = {"r": "/tmp/plugin-e92r", "v": "/tmp/plugin-e92v"}
POST = "# Postmortems (draft, Dana)\n- Timeline in UTC\n- Action items get an owner and a date\n"


def for_round(rnd):
    _, model, arm, tag = rnd.split("-")
    case = tag[0]
    base = e91.for_round(f"e91-{model}-{'c' if case == 'p' else case}{tag[1:]}")

    def seed(home):
        base.SEED_HOME(home)
        if case == "p":
            (home / "team-notes/postmortems.md").write_text(POST)

    d = dict(vars(base)); d.update(__doc__=__doc__, PLUGIN_DIR=PLUGINS[arm], SEED_HOME=seed)
    return types.SimpleNamespace(**d)
