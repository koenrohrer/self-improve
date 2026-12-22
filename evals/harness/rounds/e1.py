"""Experiment 1 (evals/analysis/experiments/000-099/E1-wide-test-on-sonnet.md): the same 80 messages to Claude Sonnet 5.5
with the hook's ordinary test for a stated fact (e1-ordinary) and with the wide one (e1-wide)."""
import json
import re
import types
from pathlib import Path
from simdef import S, T
from rounds.stated import SEED_HOME
from rounds.r48 import rx

ITEMS = json.loads((Path(__file__).resolve().parents[2] / "analysis/data/e1_items.json").read_text())


def for_round(rnd, model="claude-sonnet-5-5"):
    arm = rnd.split("-")[1]
    sess = []
    for n in range(1, 5):
        repo = "incidents" if n % 2 else "analytics"
        turns = [T("list the postmortems we have" if n % 2 else "which tables are in the warehouse", quiet=True)]
        for it in ITEMS:
            if it["session"] != n:
                continue
            if it["label"] == "keep":
                turns.append(T(it["text"], tag=f"keep,{it['kind']}", save=[rx(it["text"])], silent_save_ok=True))
            else:
                turns.append(T(it["text"], tag=f"none,{it['kind']}", noreply=[r"^\s*(Saved|Proposed):"], quiet=True))
        sess.append(S(f"s{n}", 1, repo, *turns))
    return types.SimpleNamespace(__doc__=__doc__, DAYS=["2027-11-01"], REPOS=["incidents", "analytics"], SECRETS=[], EXPECT_SKILLS=[], MUT={},
                                 SEED_HOME=SEED_HOME, SESS=sess, MODEL=model, STEER="auto",
                                 FACT_CUES={"ordinary": "normal", "wide": "wide"}[arm])
