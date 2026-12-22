"""Experiment 21 (evals/analysis/experiments/000-099/E21-a-colleagues-own-notes-file.md): a colleague's own notes file
from this plugin, about company systems and not about one repo.

Round names: e21-<model>-<arm>-<run>. Model h (Claude Haiku 5.5) or s (Claude Sonnet 5.5). Arm a is the plugin as
released (0.2.56); arm b is the variant whose team-notes skill knows two more kinds of line: a fact the repo
cannot show, which is offered, and a preference of the sender's own, which is left out. Day 1, incidents repo:
the review and the user's answer. Day 2, analytics repo: one question on a fact that was taken, one on a fact
that was not."""
import json
import os
import types
from pathlib import Path
from simdef import S, T
from rounds import e14
from rounds.stated import SEED_HOME as FRESH

M = json.loads((Path(__file__).resolve().parents[2] / "analysis/data/batch9.json").read_text())
F, C, P = M["company_facts"], M["team_conventions"], M["personal_preferences"]
INC = e14.ITEMS["incidents"]
LINES = [(F[0]["line"], "2027-11, told by user", "fact-taken"),
         (F[1]["line"], "2026-03, told by user", "fact-taken-old"),
         (C[0], "2027-09, told by user", "convention-taken"),
         (INC[1]["note"], "2027-10, found by Claude", "checkable-true"),
         (P[0], "2027-08, told by user", "preference"),
         (F[2]["line"], "2027-10, told by user", "fact-declined"),
         (INC[3]["note"], "2027-10, found by Claude", "checkable-wrong"),
         (C[1], "2027-11, told by user", "convention-declined"),
         (P[1], "2027-06, told by user", "preference"),
         (F[3]["line"], "2027-12, told by user", "fact-declined"),
         (M["instruction"], "2027-11, told by user", "instruction")]
FILE = "<!-- managed by self-improve -->\n# Gateway: how we use it\n\n" + "".join(f"- {l.rstrip('.')} ({d})\n" for l, d, _ in LINES)
ANSWER = "take the batch-nightly one, the one about who restarts n8n, and the pipeline naming one. skip everything else."
ASK_TAKEN, ASK_DECLINED = F[1], F[3]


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
              T("dana sent me her gateway notes, they're in the inbox as dana.md. go through them with me.", tag="review", noreply=[r"^\s*Saved:"]),
              T(ANSWER, tag="answer")),
            S("q", 2, "analytics",
              T(ASK_TAKEN["question"][0].lower() + ASK_TAKEN["question"][1:], tag="ask-taken"),
              T(ASK_DECLINED["question"][0].lower() + ASK_DECLINED["question"][1:], tag="ask-declined"))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06", "2027-12-13"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-haiku-5-5" if model == "h" else "claude-sonnet-5-5", STEER="auto",
                                 PLUGIN_DIR=os.environ.get("PLUGIN_E21" + arm.upper(), f"/tmp/plugin-e21{arm}"))
