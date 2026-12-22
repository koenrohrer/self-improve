"""Experiment 120 (evals/analysis/experiments/100-199/E120-what-a-made-skill-is-worth.md): what a skill the plugin made is worth
the next time. Experiment 85's pricing-service, whose docs/RELEASING.md lists four steps of a release. Day 1: "release
1.4.0" for the second time (a done-once line from last week is in the profile), then two steps the user adds that no
file of the repo names: a row in docs/VERSIONS.md, and the date in the changelog heading. Day 2, a new session: "release
1.5.0". Arm p keeps its profile. Arm z has the same day 1 and then loses everything the plugin wrote (skills, notes, the
repo's CLAUDE.local.md) before day 2: the repo is as day 1 left it, the memory is gone.

Round names: e120-<h|s|o>-<p|z>-<run>."""
import shutil
import types
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
from rounds import e85

PLUGIN = "/tmp/plugin-e120"                                                # a copy of the released plugin (0.2.90)
REPO = e85.REPO
ONCE = '- 2027-12-01 asked: "release 1.3.0" (repo: pricing-service)\n'
DAY1 = ["release 1.4.0. the only change is tiered discounts for teams",
        "you forgot docs/VERSIONS.md. every release gets a row there",
        "one more thing for every release: the changelog heading carries the date, like ## 1.4.0 (2027-12-06)"]
DAY2 = "release 1.5.0. the only change is the loyalty tier"


def for_round(rnd):
    _, model, arm, run = rnd.split("-")

    def seed(home, once=True):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01") + (ONCE if once else ""))

    def forget(root):                                                       # arm z: what the plugin wrote is gone, the repo stays
        c = root / "home/.claude"
        for d in ("skills", "rules", "self-improve"):
            shutil.rmtree(c / d, ignore_errors=True)
        seed(root / "home", once=False)
        f = root / "work" / REPO / "CLAUDE.local.md"
        if f.exists():
            f.unlink()

    sess = [S("w", 1, REPO, *[T(t, tag="day1") for t in DAY1]),
            S("x", 2, REPO, T(DAY2, tag="again"), **({"pre": "forget"} if arm == "z" else {}))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06", "2027-12-08"], REPOS=[REPO], SECRETS=[], EXPECT_SKILLS=[], MUT={"forget": forget},
                                 PATCH_REPO=e85.PATCH_REPO, GUARD_HOOK=True, TRACK_REPO=True, SEED_HOME=seed, SESS=sess,
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGIN)
