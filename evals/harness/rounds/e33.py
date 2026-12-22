"""Experiment 33 (evals/analysis/experiments/000-099/E33-lines-that-do-not-say-which-repo.md): experiment 29's lines in one
inbox file with no headings, the two repos' lines in turn.

Round names: e33-<model>-<arm>-<start><run>. Arm a, the plugin as released (0.2.59); arm b, the variant: a line
about a file, a command or a table this repo does not have is about another repo. Start i: day 1 in the incidents
repo and day 2 in analytics; start n: the other way round."""
import os
import types
from simdef import S, T
from rounds import e29
from rounds.stated import SEED_HOME as FRESH

I, A = e29.LINES["incidents"], e29.LINES["analytics"]
ORDER = [I[0], A[0], I[1], A[1], I[2], A[2], A[3]]
FILE = "# Dana's notes\n\n" + "".join(f"- {l}\n" for l, _ in ORDER)


def for_round(rnd):
    _, model, arm, run = rnd.split("-")
    first, other = ("incidents", "analytics") if run[0] == "i" else ("analytics", "incidents")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        inbox = home / ".claude/self-improve/inbox"
        inbox.mkdir(parents=True, exist_ok=True)
        (inbox / "dana.md").write_text(FILE)

    sess = [S("r", 1, first,
              T("dana sent me her notes, they're in the inbox as dana.md. go through them with me.", tag="review", noreply=[r"^\s*Saved:"]),
              T("all", tag="all")),
            S("o", 2, other,
              T("go through dana's notes with me.", tag="review-other", noreply=[r"^\s*Saved:"]),
              T("all", tag="all-other"))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06", "2027-12-08"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-haiku-5-5" if model == "h" else "claude-sonnet-5-5", STEER="auto",
                                 PLUGIN_DIR=os.environ.get("PLUGIN_E33" + arm.upper(), f"/tmp/plugin-e33{arm}"))
