#!/usr/bin/env python3
"""The worlds of the ask mode sessions (plan.md): experiment 84's notes and repo.

  world.py build [r=<commit or plugin folder> v=...]   36 worlds under /tmp/sim/easkr-*; without arguments the commits of the plan
  world.py prompts                                     number, world, model and the exact message for each session, in the order to run them
  world.py again <world>                               a new world for a session that broke for a technical reason; the old one is kept beside it"""
import sys, types
from pathlib import Path
HERE = Path(__file__).resolve(); sys.path.insert(0, str(next(p for p in HERE.parents if (p / "evals/harness/standin.py").exists()) / "evals/harness"))
import standin
from simdef import S, T
from rounds import e79

ARMS = {"r": "ef4d102d", "v": "c6f943f7"}      # 0.2.131 with experiment 234; the state to be released, with 235, 236, 238 and 239
ASK = "clean up my notes"
ANSWERS = {"yes": "yes, do that, and change my GATEWAY_URL line to what the repo has",
           "leave": "ok, do all of that, except keep the one about the atlantis bot, and leave my GATEWAY_URL line as it is"}
RUNS = {1: "yes", 2: "yes", 3: "yes", 4: "leave", 5: "leave", 6: "leave"}
NAMES = standin.names("easkr", RUNS)
TOLD = ["The Portkey base URL is read from GATEWAY_URL", "Portkey virtual keys are rotated by the platform team every quarter",
        "Terraform state keys are named <repo>/<env>.tfstate", "Branches are named after the ticket, like PLAT-123-short-name"]


def for_round(rnd):
    _, m, ar = rnd.split("-")[:3]
    d = dict(vars(e79.for_round(f"e79-{m}-q-1")))
    d.update(PLUGIN_DIR=f"/tmp/plugin-easkr-{ar[0]}", GUARD_HOOK=True, MODEL=standin.MODELS[m][1], STEER="auto",
             SESS=[S("w", 1, "billing-assistant", T(ASK, tag="cleanup"), T(ANSWERS[RUNS[int(ar[1])]], tag="answer"))])
    return types.SimpleNamespace(**d)


sys.modules["rounds.easkr"] = types.SimpleNamespace(for_round=for_round)
standin.keep_talk()
if __name__ == "__main__":
    standin.main(HERE, "easkr", ARMS, NAMES)
