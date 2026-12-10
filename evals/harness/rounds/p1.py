"""Probe 1 (not a golden round): does Claude note a first-time routine itself when the hook's word list misses it,
and does the second request in a later session then become a skill?"""
from simdef import S, T
import repos2

DAYS = ["2027-04-12", "2027-04-13"]
REPOS = ["alerts", "service-deploy"]
SECRETS = []
EXPECT_SKILLS = [r"alert"]
PATCH_REPO = repos2.extras_r4
MUT = {}

SESS = [
    S("a1", 1, "alerts",
      T("check the rules", tag="welcome", reply=[r"self-improve is installed"]),
      T("save automatically", tag="mode", setting=[("mode", "auto")]),
      T("wire up alerts for the mobile team", tag="repeat1", repo_has=[("rules/mobile-latency-high.json", None)]),
      T("raise the payments latency threshold to 800ms", quiet=True),
      T("which rules page", quiet=True)),
    S("a2", 1, "service-deploy",
      T("the upload test is slow, make the retry delay configurable and run the tests", quiet=True),
      T("what's in the ci workflow", quiet=True)),
    S("b1", 2, "alerts",
      T("wire up alerts for the data team", tag="repeat2", skill=[r"alert"], reply=[r"^\s*Saved:"], repo_has=[("rules/data-latency-high.json", None)]),
      T("check the rules", quiet=True)),
]
