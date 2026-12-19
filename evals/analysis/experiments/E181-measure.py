"""Experiment 181: Haiku with and without the model named at session start. A rule counts as saved when one notes line
(the user's notes or the repo's own) holds every pattern of RULES[case] after the turn."""
import json, re, sys
sys.path.insert(0, "/home/claude/self-improve/evals/harness")
from rounds.e181 import RULES
from scipy.stats import fisher_exact
out = {}
tot = {"n": [0, 0], "u": [0, 0]}
for arm in "nu":
    for case in RULES:
        for i in (1, 2, 3):
            w = f"e181-{arm}-{case}{i}"
            snap = json.load(open(f"/tmp/sim/{w}/snaps/x-1.json"))
            lines = [l for k, v in snap.items() if isinstance(v, str) and (k.startswith("rules/") or k.endswith("CLAUDE.local.md")) for l in v.splitlines() if l.startswith("- ")]
            rules = RULES[case]
            if case in ("p1", "p2"):          # two rules, one pattern each
                got = [any(re.search(p, l) for l in lines) for p in rules]
            else:
                got = [any(all(re.search(p, l) for p in rules) for l in lines)]
            tot[arm][0] += sum(got); tot[arm][1] += len(got)
            out[w] = {"saved": got, "lines": lines, "reply": open(f"/tmp/sim/{w}/replies/x-1.md").read()}
    print(arm, tot[arm], {c: sum(sum(out[f"e181-{arm}-{c}{i}"]["saved"]) for i in (1, 2, 3)) for c in RULES})
p = fisher_exact([[tot["n"][0], tot["n"][1] - tot["n"][0]], [tot["u"][0], tot["u"][1] - tot["u"][0]]], alternative="greater")[1]
print("one-sided p (u saves fewer):", round(p, 4))
json.dump({"totals": tot, "p": p, "worlds": out}, open("/tmp/work/e181_measure.json", "w"), indent=1)
