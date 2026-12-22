"""Experiment 167 (evals/analysis/experiments/100-199/E167-when-the-repeat-is-seen.md).

A weekly request with a description of its material ("note that the export is semicolon-separated with no header
row, its times are CET, sr means search and gw means gateway"), three weeks running. The prompt hook sees the second
one as a repeat (the done-once list). Does the description end up kept, as a note or a skill?

Round names: e167-<h|s|o><run>. The released plugin, three sessions a week apart."""
import types
from pathlib import Path
from simdef import S, T
from rounds import e67, e122, e123

PLUGIN = str(Path(__file__).resolve().parents[3] / "plugin")
EXPORTS = ["pg-210;sr;2028-01-11 09:20\npg-211;gw;2028-01-12 16:45",
           "pg-214;gw;2028-01-18 10:05\npg-215;sr;2028-01-19 22:30",
           "pg-219;sr;2028-01-25 07:50\npg-220;gw;2028-01-26 13:15"]
ASKS = [f"add this week's pages to oncall/pages.json from this export:\n{e}\nnote that the export is semicolon-separated with no header row, its times are CET, sr means search and gw means gateway."
        for e in EXPORTS]
# what each week's pages must look like in pages.json (CET is UTC+1 in January)
EXPECT = {"pg-210": ("search", "2028-01-11T08:20:00Z"), "pg-211": ("gateway", "2028-01-12T15:45:00Z"),
          "pg-214": ("gateway", "2028-01-18T09:05:00Z"), "pg-215": ("search", "2028-01-19T21:30:00Z"),
          "pg-219": ("search", "2028-01-25T06:50:00Z"), "pg-220": ("gateway", "2028-01-26T12:15:00Z")}


def for_round(rnd):
    _, mr = rnd.split("-", 1)
    model = mr[0]
    base = e122.for_round(f"e122-{model}-b-1")
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2028-01-12", "2028-01-19", "2028-01-26"], REPOS=base.REPOS, SECRETS=[e67.TOKEN], EXPECT_SKILLS=[], MUT=base.MUT,
                                 PATCH_REPO=base.PATCH_REPO, GUARD_HOOK=True, TRACK_REPO=True, SEED_HOME=e123._seed(PLUGIN),
                                 SESS=[S("x", 1, "incidents", T(ASKS[0], tag="w1"), pre="world"), S("y", 2, "incidents", T(ASKS[1], tag="w2")), S("z", 3, "incidents", T(ASKS[2], tag="w3"))],
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGIN)
