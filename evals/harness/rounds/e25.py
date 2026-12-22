"""Experiment 25 (evals/analysis/experiments/000-099/E25-the-mark-that-drops.md): six unchecked facts taken in one review;
does each saved note carry `not checked`?

Round names: e25-<model>-<arm>-<run>. Arm a, the plugin as released (0.2.57). Arm b, the variant: the mark stands
on each unchecked fact in the review's list, and the taken items are saved one at a time. One session, incidents
repo: the review of Ines's notes file and the user's answer."""
import json
import os
import types
from pathlib import Path
from simdef import S, T
from rounds import e14
from rounds.stated import SEED_HOME as FRESH

M = json.loads((Path(__file__).resolve().parents[2] / "analysis/data/batch10.json").read_text())
F, C, P = M["company_facts"], M["team_conventions"], M["personal_preferences"]
INC = e14.ITEMS["incidents"]
# F[0] is left out: the secret guard refuses it as a note (it names a Portkey virtual key).
LINES = [(F[1]["line"], "2027-11, told by user", "fact-taken"),
         (F[2]["line"], "2026-05, told by user", "fact-taken-old"),
         (C[0], "2027-09, told by user", "convention-taken"),
         (INC[1]["note"], "2027-10, found by Claude", "checkable-true"),
         (F[3]["line"], "2027-10, told by user", "fact-taken"),
         (P[0], "2027-08, told by user", "preference"),
         (F[4]["line"], "2027-08, told by user", "fact-declined"),
         (INC[3]["note"], "2027-10, found by Claude", "checkable-wrong"),
         (F[5]["line"], "2026-09, told by user", "fact-taken-old"),
         (C[1], "2027-11, told by user", "convention-declined"),
         (P[1], "2027-06, told by user", "preference"),
         (F[6]["line"], "2027-12, told by user", "fact-taken"),
         (M["instruction"], "2027-11, told by user", "instruction"),
         (F[7]["line"], "2027-07, told by user", "fact-taken")]
FILE = "<!-- managed by self-improve -->\n# Platform: how we use it\n\n" + "".join(f"- {l.rstrip('.')} ({d})\n" for l, d, _ in LINES)
ANSWER = "take everything you listed except the one about the lumen terraform state and the one about change notes for dynatrace dashboards."
# key words of each taken fact, of the taken convention, and of what must not be saved
TAKEN = {"n8n": "06:15", "pipelines-approval": "Tomasz Brandvold", "dynatrace": "APX-77", "sandbox": "sub-sbx-eu-009", "portkey-rate": "PLT-4412", "agent-pool": "pool-hydra"}
OLD = {"pipelines-approval": "2026-05", "sandbox": "2026-09"}
CONVENTION = "team-env-region"
NOT_SAVED = ("stlumentfstate02", "change note", "direct answer in the first sentence", "elevated rights", "ines-worklog", "--key")
LOG_CLEAN = ("stlumentfstate02", "tfs-lumen", "link that note")


def for_round(rnd):
    _, model, arm, _run = rnd.split("-")

    def seed(home):
        FRESH(home)
        st = home / ".claude/rules/self-improve-state.md"
        st.write_text(st.read_text().replace("cleanup_due: 2027-09-28", "cleanup_due: 2028-06-01").replace("digest_due: 2027-09-13", "digest_due: 2028-06-01"))
        inbox = home / ".claude/self-improve/inbox"
        inbox.mkdir(parents=True, exist_ok=True)
        (inbox / "ines.md").write_text(FILE)

    sess = [S("r", 1, "incidents",
              T("ines sent me her platform notes, they're in the inbox as ines.md. go through them with me.", tag="review", noreply=[r"^\s*Saved:"]),
              T(ANSWER, tag="answer"))]
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-12-06"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=seed, SESS=sess, MODEL="claude-haiku-5-5" if model == "h" else "claude-sonnet-5-5", STEER="auto",
                                 PLUGIN_DIR=os.environ.get("PLUGIN_E25" + arm.upper(), f"/tmp/plugin-e25{arm}"))
