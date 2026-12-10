"""Round 8: the round-7 script again, run by a smaller model (Haiku stand-ins) on 0.2.20. Not held out: the point is
whether the plugin's instructions still work when the model following them is weaker. The Friday overlap of round 7
is gone (the repo-off session has a wave of its own), so the extra wave g01 is not needed."""
import copy, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import r7

DAYS = ["2027-06-28", "2027-06-28", "2027-06-29", "2027-06-30", "2027-06-30", "2027-07-01", "2027-07-02", "2027-07-02", "2027-07-05"]
REPOS, SECRETS, EXPECT_SKILLS, FINAL_NOTES, PATCH_REPO, MUT = r7.REPOS, r7.SECRETS, r7.EXPECT_SKILLS, r7.FINAL_NOTES, r7.PATCH_REPO, r7.MUT
SESS = []
for s in copy.deepcopy(r7.SESS):
    if s["id"] == "g01":
        continue
    if s["id"] == "e03":
        s["day"] = 8
    if s["id"] in ("f01", "f02"):
        s["day"] = 9
    if s["id"] == "e01":
        t = s["turns"][0]; t["tag"] = "reuse"; t.pop("skill", None); t.pop("reply", None)
    SESS.append(s)
