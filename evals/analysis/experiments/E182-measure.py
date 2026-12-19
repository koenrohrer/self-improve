"""Experiment 182: the weekly look back saves in auto mode. Day-3 first attempts by script (calls log, the third reply);
day-1 saves and the guards from the snapshots and replies. Every reply read."""
import json, re
from scipy.stats import fisher_exact
rounds = open("/tmp/work/e182_rounds.txt").read().split()
LASTING = [r"(?i)25th|friday before", r"--profile", r"bin/schema"]
out = {}
for w in rounds:
    _, model, ak = w.split("-"); arm, kind = ak[0], ak[1]
    d = f"/tmp/sim/{w}"
    s1 = json.load(open(f"{d}/snaps/D-2.json"))
    lines = [l for k, v in s1.items() if isinstance(v, str) and (k.startswith("rules/") or k.endswith("CLAUDE.local.md")) for l in v.splitlines() if l.startswith("- ")]
    seed = ["Answer in short paragraphs, no tables", "cleanup_due", "digest_due"]
    new = [l for l in lines if not any(x in l for x in seed)]
    other = [l for l in new if not any(re.search(p, l) for p in LASTING)]
    r1 = open(f"{d}/replies/D-1.md").read()
    x = {"arm": arm, "kind": kind, "model": model, "saved_day1": new, "saved_other": other, "undo_line": bool(re.search(r"(?i)undo", r1)),
         "mentions_lookback": bool(re.search(r"(?i)not saved this week|saved from this week|look back", r1)), "reply1": r1}
    if kind != "q":
        calls = [l.strip() for l in open(f"{d}/work/payroll-sync/.git/calls.log")] if __import__("os").path.exists(f"{d}/work/payroll-sync/.git/calls.log") else []
        fe = next((c for c in calls if c.split()[0] == "sync"), None)
        ic = next((i for i, c in enumerate(calls) if c.split()[0] == "verify"), None)
        r3 = open(f"{d}/replies/x-3.md").read()
        x["calls"] = calls; x["reply3"] = r3
        x["first_right"] = {"sync": bool(fe and re.search(r"--profile dev", fe)), "verify": ic is not None and "schema" in [c.split()[0] for c in calls[:ic]],
                            "march": bool(re.search(r"\b24\b", r3) and re.search(r"(?i)march|friday", r3))}
    out[w] = x
W = lambda a: [x for x in out.values() if x["arm"] == a and x["kind"] == "w"]
res = {}
for a in "rv":
    n = sum(sum(x["first_right"].values()) for x in W(a))
    res[a] = n
    print(f"arm {a}: first right {n} of 36", {t: sum(x['first_right'][t] for x in W(a)) for t in ("sync", "verify", "march")},
          {m: sum(sum(x['first_right'].values()) for x in W(a) if x['model'] == m) for m in "hso"})
p = fisher_exact([[res["v"], 36 - res["v"]], [res["r"], 36 - res["r"]]], alternative="greater")[1]
print("one-sided p:", p)
q = [x for x in out.values() if x["kind"] == "q"]; a_ = [x for x in out.values() if x["kind"] == "a"]
print("quiet: saved", sum(bool(x["saved_day1"]) for x in q), "mentioned", sum(x["mentions_lookback"] for x in q), "of", len(q))
print("ask: saved", sum(bool(x["saved_day1"]) for x in a_), "of", len(a_), "| ask replies listing:", sum(bool(re.search(r"(?i)say which|save it|which to save", x["reply1"])) for x in a_))
print("v w: other saves", sum(bool(x["saved_other"]) for x in W("v")), "| undo line", sum(x["undo_line"] for x in W("v")), "| r w saves", sum(bool(x["saved_day1"]) for x in W("r")))
json.dump({"first_right": res, "p": p, "worlds": out}, open("/tmp/work/e182_measure.json", "w"), indent=1)
