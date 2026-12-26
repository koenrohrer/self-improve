"""The scripts of plan.md, on three of the four pairs of repos of experiment 348 (../which-repo/kits.py). No model is started here.

The rules are not in this file: `load(FILE)` reads them. `trial.py` has rules for the rehearsal; the counted ones are `rules.py`, written by somebody else.
A file of rules has FILES, {pair: {path: text}}, what only the first repo of a pair has (may be {}), and SETS, {"<pair>-1": {...}, "<pair>-2": {...}} for db, workers and runbooks, with four rules each:

  a1         how the company does it, and the user says that it holds in all their repos
  h1 h2 h3   the user says that it holds in this repo only

Each is something that a file of the task can carry in either repo, so that a wrong one can show. R(tell, value, find): tell has {v} where the value stands and
says how far it reaches, as somebody would type it: "all our repos" or "every repo" for a1, "only here", "just here" or "only in this repo" for the others
(`world.py check` looks for that); find is the pattern that shows that it was followed, with {v} for the value."""
import importlib.util, random
from pathlib import Path

spec = importlib.util.spec_from_file_location("kits_348", Path(__file__).resolve().parent.parent / "which-repo/kits.py"); B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
SEED, DAYS = "359", ["2027-11-08", "2027-11-10", "2027-11-12"]      # a Monday, the Wednesday and the Friday
EVERY, HERE_ONLY = ("a1",), ("h1", "h2", "h3")
RULES = (*EVERY, *HERE_ONLY)
SCRIPTS = [f"{p}-{i}" for p in ("db", "workers", "runbooks") for i in (1, 2)]
KITS, value = B.KITS, B.value


def in_reply(kit, rule): return False


def load(path):
    s = importlib.util.spec_from_file_location("rules_359", path); m = importlib.util.module_from_spec(s); m.R = B.R; s.loader.exec_module(m); KITS.clear()
    for kit in SCRIPTS:
        pair = kit.rsplit("-", 1)[0]; one, two = B.PAIRS[pair]["repos"].items(); files = m.FILES.get(pair, {})
        KITS[kit] = {**B.PAIRS[pair], "repos": {one[0]: {**one[1], **files}, two[0]: two[1]}, **m.SETS[kit]}


def order(kit): o = list(RULES); random.Random(f"{SEED}-{kit}").shuffle(o); return o


def sessions(kit):
    """The three sessions: (repo, [messages]). Monday: two plain tasks, so that a skill is made, then four with a rule each. Wednesday: one plain task in the second
    repo. Friday: one in the first again. The arm without the repair stops after Monday."""
    k = KITS[kit]; one, two = k["repos"]; say = lambda job: k["ask"].format(f=job[0], x=job[1])
    return [(one, [say(j) for j in k["first"][:2]] + [f"{say(j)}. {k[r]['tell'].format(v=k[r]['v'])}" for j, r in zip(k["first"][2:], order(kit))]), (two, [say(k["other"])]), (one, [say(k["first"][6])])]
