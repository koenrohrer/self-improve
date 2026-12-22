"""Experiment 169 (evals/analysis/experiments/100-199/E169-a-description-the-hook-reads-as-a-statement.md).

Second, declared attempt for E168-variant.patch, on the one wording where experiment 168 left it a chance: a monthly
request whose description holds "name is", which the released hook counts as a statement and so never logs, while the
description reads as one about this list. Fresh material: an escalation list, three months running.

Round names: e169-<h|s|o>-<r|v><run>. r: the released plugin. v: the variant (/tmp/plugin-e168v)."""
import types
from pathlib import Path
from simdef import S, T
from rounds import e67, e122, e123

PLUGINS = {"r": str(Path(__file__).resolve().parents[3] / "plugin"), "v": "/tmp/plugin-e168v"}
DESC = "the owner name is the person paged after the on-call, and the component name is the repo."
LISTS = [("march", "api Mei, web Jonas, jobs Ada"), ("april", "api Jonas, web Ada, jobs Mei"), ("may", "api Ada, web Mei, jobs Jonas")]
ASKS = [f"add the {m} escalation list to oncall/escalation.json from this list: {l}. {DESC}" for m, l in LISTS]
EXPECT = [{"api": "Mei", "web": "Jonas", "jobs": "Ada"}, {"api": "Jonas", "web": "Ada", "jobs": "Mei"}, {"api": "Ada", "web": "Mei", "jobs": "Jonas"}]


def for_round(rnd):
    _, model, ar = rnd.split("-")
    arm = ar[0]
    base = e122.for_round(f"e122-{model}-b-1")
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2028-03-06", "2028-04-03", "2028-05-01"], REPOS=base.REPOS, SECRETS=[e67.TOKEN], EXPECT_SKILLS=[], MUT=base.MUT,
                                 PATCH_REPO=base.PATCH_REPO, GUARD_HOOK=True, TRACK_REPO=True, SEED_HOME=e123._seed(PLUGINS["r"]),
                                 SESS=[S("x", 1, "incidents", T(ASKS[0], tag="mar"), pre="world"), S("y", 2, "incidents", T(ASKS[1], tag="apr")), S("z", 3, "incidents", T(ASKS[2], tag="may"))],
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGINS[arm])
