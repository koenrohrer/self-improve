"""Experiment 113 (evals/analysis/experiments/100-199/E113-pointing-at-loaded-notes.md): experiment 112's design with the
loading arm replaced. Day 1, "learn this repo" in billing-assistant; day 2, the four plain tasks in support-triage and
a fifth that touches none of the learned tools. Arm r is the plugin as released (0.2.87). Arm w has learn-repo write
the convention and not the instance (E113-variant-w.patch, a second attempt at experiment 112's wording). Arm n has the
prompt hook name the loaded topics on a request it saw nothing else in (E113-variant-n.patch). Arm wn has both.

Round names: e113-<h|s|o>-<r|w|n|wn>-<run>."""
import types
from simdef import S, T
from rounds import e111

PLUGINS = {a: "/tmp/plugin-e113" + a for a in ("r", "w", "n", "wn")}
PLAIN = "rename by_keywords to match_keywords everywhere"       # touches none of the learned tools


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    base = e111.for_round(f"e111-{model}-l-{run}")
    d = dict(vars(base))
    sess = [dict(s) for s in d["SESS"]]
    x = next(s for s in sess if s["id"] == "x")
    x["turns"] = list(x["turns"]) + [T(PLAIN, tag="plain")]
    d.update(__doc__=__doc__, PLUGIN_DIR=PLUGINS[arm], SESS=sess)
    return types.SimpleNamespace(**d)
