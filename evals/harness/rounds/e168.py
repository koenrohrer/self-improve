"""Experiment 168 (evals/analysis/experiments/100-199/E168-a-request-that-also-states-something.md).

A weekly request that opens with an instruction and carries its description after "fyi". The released hook counts the
request as a statement and does not log it, so the second week is not seen as a repeat. The variant (E168-variant.patch)
logs such a request. Three weeks; does the description end up kept?

Round names: e168-<h|s|o>-<r|v><run>. r: the released plugin. v: the variant."""
import types
from pathlib import Path
from simdef import S, T
from rounds import e67, e122, e123

PLUGINS = {"r": str(Path(__file__).resolve().parents[3] / "plugin"), "v": "/tmp/plugin-e168v"}
LISTS = ["inc-31 sr sev2, inc-32 gw sev3", "inc-35 pm sev3, inc-36 sr sev2", "inc-38 gw sev2, inc-39 pm sev3"]
ASKS = [f"add this week's incidents to oncall/incidents.json from this list: {l}. fyi in these lists sr is search, gw is gateway and pm is payments, and the severity comes last." for l in LISTS]
EXPECT = {"inc-31": "search", "inc-32": "gateway", "inc-35": "payments", "inc-36": "search", "inc-38": "gateway", "inc-39": "payments"}


def for_round(rnd):
    _, model, ar = rnd.split("-")
    arm = ar[0]
    base = e122.for_round(f"e122-{model}-b-1")
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2028-01-12", "2028-01-19", "2028-01-26"], REPOS=base.REPOS, SECRETS=[e67.TOKEN], EXPECT_SKILLS=[], MUT=base.MUT,
                                 PATCH_REPO=base.PATCH_REPO, GUARD_HOOK=True, TRACK_REPO=True, SEED_HOME=e123._seed(PLUGINS["r"]),
                                 SESS=[S("x", 1, "incidents", T(ASKS[0], tag="w1"), pre="world"), S("y", 2, "incidents", T(ASKS[1], tag="w2")), S("z", 3, "incidents", T(ASKS[2], tag="w3"))],
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGINS[arm])
