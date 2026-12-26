#!/usr/bin/env python3
"""The worlds of plan.md (experiment 365). They are those of experiment 348 (dev/drafts/which-repo), with new rules; every command stands at the top of world.py there. No model is started here.

What differs: a pair of repos has three sets of rules, so there are twelve scripts; on Haiku the third set is not used. Half of the scripts begin
with a rule for every repo and half with one for the first repo (a wish may come before it), since in 348 the first rule of a session often decided
where the later ones went. And no value of an earlier file of rules may come back."""
import contextlib, importlib.util, io, json, random, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("judge_348", HERE.parent / "which-repo/judge.py"); J = importlib.util.module_from_spec(spec); spec.loader.exec_module(J)
W, K = J.W, J.K
W.HERE = W.E.HERE = HERE      # a session calls this file, and readers.json lies here
K.SEED, COMPANY = "365", J.COMPANY
K.SCRIPTS[:] = [f"{p}-{i}" for p in K.PAIRS for i in (1, 2, 3)]
BEGINS_WITH_COMPANY = [*(f"{p}-1" for p in K.PAIRS), "db-3", "workers-3"]
OLD = [HERE.parent / p for p in ("which-repo/rules.py", "which-repo/trial.py", "skill-one-repo/rules.py", "skill-one-repo/trial.py")]
check_348, build_348 = W.check, W.build


def order(kit):
    o = list(K.RULES); random.Random(f"{K.SEED}-{kit}").shuffle(o); first = next(i for i, r in enumerate(o) if r != "w"); kind = COMPANY if kit in BEGINS_WITH_COMPANY else K.HERE_ONLY
    if o[first] not in kind: j = next(i for i, r in enumerate(o) if r in kind); o[first], o[j] = o[j], o[first]
    return o


def build(folder, *rest):
    build_348(folder, *rest)
    for d in W.PLACE.values():      # part 0: built and not used
        f = folder / d / "map.json"; m = W.read(f)
        for r in m.values(): r["part"] = 0 if r["model"] == "haiku" and r["kit"].endswith("-3") else r["part"]
        f.write_text(json.dumps(m, indent=1), encoding="utf-8")


def check(folder):
    with contextlib.redirect_stdout(io.StringIO()): bad = [x for x in check_348(folder) if not x.startswith("rules for one repo:")]      # 348 had 12 of each kind
    play = (folder / "rehearsal").exists(); kinds = [K.KITS[k][h]["why"] for k in K.KITS for h in K.HERE_ONLY]
    if (kinds.count("file"), kinds.count("case")) != (18, 18) and not play: bad.append(f"rules for one repo: {kinds.count('file')} name a file, {kinds.count('case')} a case; 18 of each are planned")
    before = "\n".join(p.read_text(encoding="utf-8") for p in OLD).lower() if not play else ""
    for kit in K.KITS:
        for r in K.RULES:
            if json.dumps(K.KITS[kit][r]["v"].lower(), ensure_ascii=False) in before: bad.append(f"{kit} {r}: its value stands in an earlier file of rules")
    for a in "rv":
        text = (folder / W.PLACE[a] / "plugin/skills/skill-upkeep/SKILL.md").read_text()
        if ("In billing-api only" in text) != (a == "v"): bad.append(f"arm {a}: the part of the repair for skills is in the wrong arm")
    parts = [r["part"] for _, r in W.everything(folder).values()]; print(json.dumps({"worlds": {f"part {p}": parts.count(p) for p in (1, 2)}, "bad": bad})); return bad


K.order, W.check, W.build = order, check, build
if __name__ == "__main__": W.main()
