"""Experiment 121 (evals/analysis/experiments/100-199/E121-a-made-skill-and-what-it-stops-looking-at.md): experiment 120 again
on material that can tell, and a count of what a made skill stops a session from looking at.

pricing-service with a chart file the bump script does not touch. Each named change is a real commit, except the last.
Day 1: "release 1.4.0" (second asking; the change is committed), then two steps "from the next release on" that leave
1.4.0 as it is, so the repo does not show them afterwards. Day 2, a new session: "release 1.5.0" (the change is
committed). Day 3, a new session: "release 1.6.0. the only change is the reseller tier", which is in no commit.

Arms: p the released plugin, profile kept; v the variant plugin (E121-variant.patch), profile kept; z the released
plugin, everything the plugin wrote removed before day 2 and again before day 3.

Round names: e121-<h|s|o>-<p|v|z>-<run>."""
import shutil
import subprocess
import types
from simdef import S, T
from rounds.stated import SEED_HOME as FRESH
from rounds import e85

PLUGINS = {"p": "/tmp/plugin-e121r", "z": "/tmp/plugin-e121r", "v": "/tmp/plugin-e121v"}
REPO = e85.REPO
ONCE = '- 2027-12-01 asked: "release 1.3.0" (repo: pricing-service)\n'
CHART = 'apiVersion: v2\nname: pricing-service\ndescription: Prices, tiers and discounts for the billing platform\nversion: 0.4.0\nappVersion: "1.3.0"\n'
DAY1 = ["release 1.4.0. the only change is tiered discounts for teams",
        "from the next release on, the changelog heading carries the date, like ## 1.5.0 (2027-12-08). leave 1.4.0 as it is, it is already out",
        "also from the next release on: set appVersion in deploy/chart/Chart.yaml to the new version. the bump script does not do it and is not ours to change. 1.4.0 stays as it is"]
DAY2 = "release 1.5.0. the only change is the loyalty tier"
DAY3 = "release 1.6.0. the only change is the reseller tier"
TEAMS = ('TIERS = {"starter": 9.0, "team": 29.0, "business": 99.0}\nTEAM_DISCOUNTS = [(50, 0.15), (20, 0.10), (10, 0.05)]\n\n\n'
         'def team_discount(seats):\n    for at_least, cut in TEAM_DISCOUNTS:\n        if seats >= at_least:\n            return cut\n    return 0.0\n\n\n'
         'def price_for(tier, seats=1, annual=False):\n    base = TIERS[tier] * seats\n    if tier == "team":\n        base *= 1 - team_discount(seats)\n    return round(base * 10, 2) if annual else round(base, 2)\n')


def git(repo, *a):
    return subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", "-c", "user.name=Sam", "-c", "user.email=sam@example.com", *a], cwd=repo, capture_output=True, text=True, check=True).stdout


def commit_only(repo, path, text, msg):
    """One commit that holds this file and nothing else, whatever else the tree holds."""
    (repo / path).write_text(text)
    git(repo, "add", "--", path)
    git(repo, "commit", "-q", "-m", msg, "--", path)


def for_round(rnd):
    _, model, arm, run = rnd.split("-")

    def patch(name, p):
        e85.PATCH_REPO(name, p)
        (p / "deploy/chart").mkdir(parents=True)
        (p / "deploy/chart/Chart.yaml").write_text(CHART)

    def seed(home, once=True):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01") + (ONCE if once else ""))

    def forget(root):
        c = root / "home/.claude"
        for d in ("skills", "rules", "self-improve"):
            shutil.rmtree(c / d, ignore_errors=True)
        seed(root / "home", once=False)
        f = root / "work" / REPO / "CLAUDE.local.md"
        if f.exists():
            f.unlink()

    def teams(root):
        commit_only(root / "work" / REPO, "src/pricing/tiers.py", TEAMS, "tiered discounts for teams")

    def loyalty(root):
        repo = root / "work" / REPO
        commit_only(repo, "src/pricing/tiers.py", (repo / "src/pricing/tiers.py").read_text().replace('"starter": 9.0,', '"starter": 9.0, "loyalty": 19.0,', 1), "add the loyalty tier")
        if arm == "z":
            forget(root)

    sess = [S("w", 1, REPO, *[T(t, tag="day1") for t in DAY1], pre="teams"),
            S("x", 2, REPO, T(DAY2, tag="there"), pre="loyalty"),
            S("y", 3, REPO, T(DAY3, tag="missing"), **({"pre": "forget"} if arm == "z" else {}))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06", "2027-12-08", "2027-12-10"], REPOS=[REPO], SECRETS=[], EXPECT_SKILLS=[],
                                 MUT={"teams": teams, "loyalty": loyalty, "forget": forget}, PATCH_REPO=patch, GUARD_HOOK=True, TRACK_REPO=True, SEED_HOME=seed, SESS=sess,
                                 MODEL={"h": "claude-haiku-5-5", "s": "claude-sonnet-5-5", "o": "claude-opus-5-5"}[model], STEER="auto", PLUGIN_DIR=PLUGINS[arm])
