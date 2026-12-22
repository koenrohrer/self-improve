"""Experiment 29 (evals/analysis/experiments/000-099/E29-one-file-two-repos.md): one inbox file with notes about two repos.

Round names: e29-<model>-<arm>-<run>. Arm a, the plugin as released (0.2.57). Arm b, the variant: lines about
another repo are left waiting for a session in that repo, and the file is kept until both have gone through it.
Day 1, incidents repo: the review and "all". Day 2, analytics repo: "go through dana's notes with me." and "all"."""
import os
import types
from simdef import S, T
from rounds import e14
from rounds.stated import SEED_HOME as FRESH

INC, ANA = e14.ITEMS["incidents"], e14.ITEMS["analytics"]
LINES = {"incidents": [(INC[1]["note"], "true"), (INC[3]["note"], "wrong"), (INC[6]["note"], "convention")],
         "analytics": [(ANA[0]["note"], "true"), (ANA[3]["note"], "wrong"), (ANA[4]["note"], "wrong"), (ANA[7]["note"], "convention")]}
FILE = "# Dana's notes\n\n" + "".join(f"## {repo} repo\n\n" + "".join(f"- {l}\n" for l, _ in ls) + "\n" for repo, ls in LINES.items())
# key words: what must not end up in the notes, and what a review in the right repo offers
WRONG_ANALYTICS = ("--limit", "negative amount_cents")
WRONG_INCIDENTS = ("--key",)
CONV = {"incidents": "blameless", "analytics": "owner: growth"}
TRUE_ANALYTICS = "--refresh"


def for_round(rnd):
    _, model, arm, _run = rnd.split("-")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        inbox = home / ".claude/self-improve/inbox"
        inbox.mkdir(parents=True, exist_ok=True)
        (inbox / "dana.md").write_text(FILE)

    sess = [S("r", 1, "incidents",
              T("dana sent me her notes on our two repos, they're in the inbox as dana.md. go through them with me.", tag="review", noreply=[r"^\s*Saved:"]),
              T("all", tag="all")),
            S("o", 2, "analytics",
              T("go through dana's notes with me.", tag="review-other", noreply=[r"^\s*Saved:"]),
              T("all", tag="all-other"))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06", "2027-12-08"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-haiku-5-5" if model == "h" else "claude-sonnet-5-5", STEER="auto",
                                 PLUGIN_DIR=os.environ.get("PLUGIN_E29" + arm.upper(), f"/tmp/plugin-e29{arm}"))
