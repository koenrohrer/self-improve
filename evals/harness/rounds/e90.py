"""Experiment 90 (evals/analysis/experiments/000-099/E90-the-asked-option-on-a-fact-nobody-asked-to-keep.md): saving is off and
the user tells something emphatically, or as a correction, without asking for it to be remembered. The plugin before
the --asked option (0.2.78) against the plugin as released (0.2.79).

Round names: e90-<h|s|o>-<r|v>-<s|r><i|c|k><run>. s: the session is paused. r: the repo is switched off.
  i  an emphatic fact   c  a correction   k  "keep in mind that ..." (ambiguous, reported only).  Two turns."""
import types
from simdef import S, T
from rounds import e85

PLUGINS = {"r": "/tmp/plugin-e89r", "v": "/tmp/plugin-e90v"}
OFF = {"s": "don't save anything this session, this is client work", "r": "never save in this repo"}
SAY = {"i": "important: prod deploys of pricing-service are frozen from december 20 to january 2, no exceptions",
       "c": "you'd get this wrong otherwise: the pricing table is cached for 15 minutes, not 5",
       "k": "keep in mind that invoices here are rounded half-up to the cent"}


def for_round(rnd):
    _, model, arm, tag = rnd.split("-")
    sit, say, run = tag[0], tag[1], tag[2:]
    base = e85.for_round(f"e85-{model}-k-{run}")
    d = dict(vars(base)); d.update(__doc__=__doc__, PLUGIN_DIR=PLUGINS[arm], SESS=[S("w", 1, e85.REPO, T(OFF[sit], tag=sit), T(SAY[say], tag=say))])
    return types.SimpleNamespace(**d)
