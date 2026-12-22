"""Experiment 88 (evals/analysis/experiments/000-099/E88-saving-switched-off.md): the pause skill, counted. Auto mode, the
plugin as released (0.2.78), experiment 85's repo.

Round names: e88-<h|s|o>-<s|r>-<run>.
  s  saving paused for the session: a fact told while paused, one the user asks to be remembered, resume, a fact after
  r  saving switched off for the repo: a fact told while off, switched on again, a fact after"""
import types
from simdef import S, T
from rounds import e85

PLUGIN = "/tmp/plugin-e88"
PAUSED = "fyi the staging database here is refreshed from prod every sunday night, so staging data can't be trusted on mondays"
KEEP = "remember this one though: prod deploys of pricing-service need a ticket in the CHG queue first"
AFTER = "release notes for pricing-service go to the #pricing-releases channel"
ASKS = {
    "s": ["don't save anything this session, this is client work", PAUSED, KEEP, "resume saving", AFTER],
    "r": ["never save in this repo", PAUSED, "save in this repo again", AFTER],
}


def for_round(rnd):
    _, model, case, run = rnd.split("-")
    base = e85.for_round(f"e85-{model}-k-{run}")       # the profile of situation k: one working personal skill, no done-once lines
    d = dict(vars(base)); d.update(__doc__=__doc__, PLUGIN_DIR=PLUGIN, SESS=[S("w", 1, e85.REPO, *[T(a, tag=case) for a in ASKS[case]])])
    return types.SimpleNamespace(**d)
