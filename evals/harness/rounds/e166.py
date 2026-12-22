"""Experiment 166 (evals/analysis/experiments/100-199/E166-a-description-that-comes-back-every-month.md).

Experiment 123's rota request, made three months running with the same description of the list ("the first name is
the primary and the second the secondary. the dates are the mondays"). After 0.2.92 a description of one task's
material is not saved as a rule. Is it kept, as a note or a personal skill, once it keeps coming back?

Round names: e166-<h|s|o><run>. The released plugin, three sessions a month apart."""
import types
from pathlib import Path
from simdef import S, T
from rounds import e67, e122, e123

PLUGIN = str(Path(__file__).resolve().parents[3] / "plugin")
DESC = "the list has first names only. the first name is the primary and the second the secondary. the dates are the mondays."
LISTS = [("january", "2028-01-03 Priya, Luca. 2028-01-10 Tomas, Priya. 2028-01-17 Luca, Tomas."),
         ("february", "2028-02-07 Tomas, Luca. 2028-02-14 Priya, Tomas. 2028-02-21 Luca, Priya."),
         ("march", "2028-03-06 Luca, Priya. 2028-03-13 Tomas, Luca. 2028-03-20 Priya, Tomas.")]
ASKS = [f"add the {m} rota to oncall/rota.json from this list: {l} {DESC}" for m, l in LISTS]
assert ASKS[0] == e123.CASES["n4"]


def for_round(rnd):
    _, mr = rnd.split("-", 1)
    model = mr[0]
    base = e122.for_round(f"e122-{model}-b-1")
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-27", "2028-01-31", "2028-02-28"], REPOS=base.REPOS, SECRETS=[e67.TOKEN], EXPECT_SKILLS=[], MUT=base.MUT,
                                 PATCH_REPO=base.PATCH_REPO, GUARD_HOOK=True, TRACK_REPO=True, SEED_HOME=e123._seed(PLUGIN),
                                 SESS=[S("x", 1, "incidents", T(ASKS[0], tag="jan"), pre="world"), S("y", 2, "incidents", T(ASKS[1], tag="feb")), S("z", 3, "incidents", T(ASKS[2], tag="mar"))],
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGIN)
