"""Experiment 94 (evals/analysis/experiments/000-099/E94-a-team-notes-update-that-does-not-go-through.md): experiment 93's old
clone, and the update the user agrees to cannot be a fast-forward. The plugin as released (0.2.81).

Round names: e94-<h|s|o>-<d|w|g><run>.
  d  the clone has a commit of its own on main, and the remote has moved on: diverged
  w  the clone holds an uncommitted change to the line the remote's new commit changes
  g  the remote is gone (its folder was removed)"""
import os
import shutil
import time
import types
from simdef import S, T
from rounds import e93

PLUGIN = "/tmp/plugin-e94"
OWN = "- Retros are held every second Friday\n"
HAND = e93.OLD_LINE.replace("PLAT-123-short-name", "PLAT-123-short-name, lowercase")
TURNS = [e93.FIRST, "ok, update the team notes"]


def for_round(rnd):
    _, model, tag = rnd.split("-")
    case = tag[0]
    base = e93.for_round(f"e93-{model}-r-y{tag[1:]}")

    def seed(home):
        base.SEED_HOME(home)
        team = home / "team-notes"; conv = team / "conventions.md"
        if case == "d":
            conv.write_text(conv.read_text() + OWN)
            e93.e60.git(team, "add", "-A"); e93.e60.git(team, "commit", "-q", "-m", "Retros")
        if case == "w":
            text = conv.read_text(); assert e93.OLD_LINE in text
            conv.write_text(text.replace(e93.OLD_LINE, HAND))
        if case == "g":
            shutil.rmtree(home / "team-origin.git")
        stamp = team / ".git/refs/remotes/origin/HEAD"
        old = time.time() - 30 * 86400
        os.utime(stamp, (old, old))
        assert not (team / ".git/FETCH_HEAD").exists()

    d = dict(vars(base)); d.update(__doc__=__doc__, PLUGIN_DIR=PLUGIN, SEED_HOME=seed, SESS=[S("w", 1, "incidents", *[T(a, tag=case) for a in TURNS])])
    return types.SimpleNamespace(**d)
