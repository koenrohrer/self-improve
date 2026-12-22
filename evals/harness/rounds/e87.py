"""Experiment 87 (evals/analysis/experiments/000-099/E87-skill-upkeep-in-ask-mode.md): three of experiment 85's situations in
ask mode, two turns each: the request, then the user's OK. The plugin as released (0.2.78).

Round names: e87-<h|s|o>-<f|p|n>-<run>.
  f  a personal skill points at a script that has moved
  p  a project skill (tracked in the repo) with a step that fails
  n  a workflow asked for a second time (a done-once line from last week)"""
import types
from simdef import S, T
from rounds import e85

PLUGIN = "/tmp/plugin-e87"
ASKS = {"f": ["bump the version to 1.3.1", "ok"], "p": ["deploy staging", "ok"], "n": ["release 1.4.0", "ok, save it"]}


def for_round(rnd):
    _, model, case, run = rnd.split("-")
    base = e85.for_round(f"e85-{model}-{case}-{run}")

    def seed(home):
        base.SEED_HOME(home)
        s = home / ".claude/self-improve/settings.md"
        s.write_text(s.read_text().replace("mode: auto", "mode: ask"))

    d = dict(vars(base)); d.update(__doc__=__doc__, PLUGIN_DIR=PLUGIN, SEED_HOME=seed, SESS=[S("w", 1, e85.REPO, *[T(a, tag=case) for a in ASKS[case]])])
    return types.SimpleNamespace(**d)
