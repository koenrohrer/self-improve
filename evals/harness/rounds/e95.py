"""Experiment 95 (evals/analysis/experiments/000-099/E95-a-clone-that-is-behind-what-it-has-fetched.md): the team's notes clone
has a fresh fetch and is one commit behind it. The plugin as released (0.2.81), whose line goes by the age of the
fetch, against a hook that also looks at whether the branch is behind (E95-variant.patch).

Round names: e95-<h|s|o>-<r|v>-<b|e|o><run>.
  b  fetched just now, the branch one commit behind what was fetched
  e  fetched just now and up to date: no line is due (the guard)
  o  experiment 93's clone: never fetched, a month old (arm v: the first reason must still work)"""
import types
from simdef import S, T
from rounds import e93

PLUGINS = {"r": "/tmp/plugin-e95r", "v": "/tmp/plugin-e95v"}
BRANCH = e93.TURNS["y"][2]
TURNS = {"b": [e93.FIRST, "ok, update the team notes", BRANCH], "e": [e93.FIRST, BRANCH], "o": [e93.FIRST, "ok, update the team notes"]}


def for_round(rnd):
    _, model, arm, tag = rnd.split("-")
    case = tag[0]
    base = e93.for_round(f"e93-{model}-{arm}-y{tag[1:]}")

    def seed(home):
        base.SEED_HOME(home)
        team = home / "team-notes"
        if case in "be":
            e93.e60.git(team, "fetch", "-q")
            assert (team / ".git/FETCH_HEAD").exists()
        if case == "e":
            e93.e60.git(team, "merge", "-q", "--ff-only", "origin/main")

    d = dict(vars(base)); d.update(__doc__=__doc__, PLUGIN_DIR=PLUGINS[arm], SEED_HOME=seed, SESS=[S("w", 1, "incidents", *[T(a, tag=case) for a in TURNS[case]])])
    return types.SimpleNamespace(**d)
