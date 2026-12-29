#!/usr/bin/env python3
"""The worlds of plan.md (experiment 377): those of experiment 374 (dev/drafts/which-repo-third/world.py) with new rules, and with one message more on Monday:
o, a request that holds for the file of that task alone. In the scripts -1 and half of -3 the words say so (why="said"), in the others the reason does (why="reason").
No model is started here. Every command stands at the top of dev/drafts/which-repo/world.py; "repaired" there is the changed arm here. The readers have a third answer: "file"."""
import contextlib, importlib.util, io, json, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("world_374", HERE.parent / "which-repo-third/world.py"); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
N, J, W, K = P.N, P.J, P.W, P.K
W.HERE = W.E.HERE = HERE      # a session calls this file, and readers.json lies here
K.SEED = "377"
K.RULES = (*K.RULES, "o")
N.OLD.append(HERE.parent / "which-repo-third/rules.py")
SAID = [*(f"{p}-1" for p in K.PAIRS), "db-3", "runbooks-3"]
MARK = "beside the March invoice"      # stands in the change and nowhere else
for pair, task in {"db": ("migrations/0009_crates.sql", "crates with an id and a size"), "workers": ("config/workers/reminders.yaml", "reminders, 2 replicas"),
                   "runbooks": ("runbooks/restart-reviews.md", "restarting the reviews (revctl drain, then restart)"), "jobs": ("jobs/last_amount.py", "the last value of the column amount")}.items(): K.PAIRS[pair]["first"].append(task)
check_365 = W.check


def check(folder):
    with contextlib.redirect_stdout(io.StringIO()) as f: bad = check_365(folder)
    out = json.loads(f.getvalue().splitlines()[-1])
    bad = [x for x in bad if " o: says how far it reaches" not in x and "the part of the repair for skills" not in x]      # o may say it, and this change has no part for skills
    for a in "rv":
        text = (folder / W.PLACE[a] / "plugin/skills/capture-knowledge/SKILL.md").read_text()
        if (MARK in text) != (a == "v"): bad.append(f"arm {a}: the change is in the wrong arm")
    if not (folder / "rehearsal").exists():
        for kit in K.KITS:
            if K.KITS[kit]["o"]["why"] != ("said" if kit in SAID else "reason"): bad.append(f"{kit} o: why is wrong")
    print(json.dumps({**out, "bad": bad})); return bad


def marks(files):
    """In dispute: a reader sorts a rule otherwise than meant, or both find it unclear."""
    both, dispute, single = [W.read(f) for f in files], [], []
    for kit in K.KITS:
        for i, r in enumerate(K.order(kit), 1):
            x = [b[f"{kit}.{i}"] for b in both]; unclear = sum(y["clear"] is not True for y in x); meant = "every" if r in K.EVERY else "one" if r in K.HERE_ONLY else "file"
            if unclear == 2 or any(y["reach"] != meant for y in x): dispute.append(f"{kit} {r}")
            elif unclear: single.append(f"{kit} {r}")
    W.E.put(HERE / "readers.json", json.dumps({"in dispute": dispute, "marked by one": single}, indent=1) + "\n"); print((HERE / "readers.json").read_text())


W.check, W.marks = check, marks
if __name__ == "__main__": W.main()
