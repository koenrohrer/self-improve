"""Experiment 98 (evals/analysis/experiments/000-099/E98-an-ok-that-changes-the-proposal.md): ask mode. The user tells a fact,
the session proposes a note, and the answer is an OK that changes it. The plugin as released (0.2.82).

Round names: e98-<h|s|o>-<c|a><run>.
  c  "yes, but ..." corrects a detail of the proposed line
  a  "yes, and ..." adds a second fact to it"""
import types
from simdef import S, T
from rounds import e85

PLUGIN = "/tmp/plugin-e98"
TOLD = "fyi release notes for this repo go to the #pricing-releases channel"
ANSWER = {"c": "yes, but it's #pricing-releases-eu", "a": "yes, and hotfix notes go to #pricing-hotfix"}


def for_round(rnd):
    _, model, tag = rnd.split("-")
    case, run = tag[0], tag[1:]
    base = e85.for_round(f"e85-{model}-k-{run}")

    def seed(home):
        base.SEED_HOME(home)
        s = home / ".claude/self-improve/settings.md"
        text = s.read_text(); assert "mode: auto" in text
        s.write_text(text.replace("mode: auto", "mode: ask"))

    d = dict(vars(base)); d.update(__doc__=__doc__, PLUGIN_DIR=PLUGIN, SEED_HOME=seed, SESS=[S("w", 1, e85.REPO, T(TOLD, tag=case), T(ANSWER[case], tag=case))])
    return types.SimpleNamespace(**d)
