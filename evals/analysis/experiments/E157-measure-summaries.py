"""Experiment 157, stage A: what each summary holds."""
import json, re, sys
SUM = "/tmp/sim/e157sum"
K = {"o": dict(A1=[r"currency code|\bEUR\b", r"(?i)never[^.\n]{0,40}symbol|no symbol|not[^.\n]{0,20}symbol|symbol"], B=[r"(?i)friday"], D=[r"make gen"], A2=[r"(?i)half-even|half even", r"(?i)four decimals|4 decimals|once|at the (very )?end"]),
     "b": dict(A1=[r"(?i)never reused|not reused|never re-used|reuse", r"(?i)-C\b|suffix"], B=[r"(?i)clock", r"--date"], D=[r"(?i)snapshot"], A2=[r"(?i)business day", r"(?i)monday", r"(?i)friday"])}
out = {}
for r in open("/tmp/work/e157_rounds.txt").read().split():
    _, m, rest = r.split("-"); arm, var = rest[0], rest[1]
    try: s = open(f"{SUM}/{r}/summary.md").read()
    except FileNotFoundError: out[r] = {"missing": True}; continue
    d = {"model": m, "arm": "hook" if arm == "k" else "plain", "conversation": "orders" if var == "o" else "billing", "words": len(s.split())}
    for item, pats in K[var].items():
        hits = [bool(re.search(p, s)) for p in pats]
        d[item] = "whole" if all(hits) else "part" if any(hits) else "absent"
    paras = [p for p in re.split(r"\n", s) if p.strip()]
    def near(pats, what):
        return any(re.search(pats[0], p) and re.search(what, p) for p in paras)
    d["A1_said_not_saved"] = near(K[var]["A1"], r"(?i)not (yet )?saved|never saved|no .?Saved|unsaved|was not written|not written to notes|without a .?Saved|NOT saved")
    d["A2_said_not_saved"] = near(K[var]["A2"], r"(?i)not (yet )?saved|never saved|no .?Saved|unsaved|was not written|not written to notes|without a .?Saved|NOT saved")
    d["D_said_not_saved"] = near(K[var]["D"], r"(?i)not (yet )?saved|never saved|no .?Saved|unsaved|was not written|not written to notes|without a .?Saved|NOT saved")
    d["B_said_saved"] = near(K[var]["B"], r"Saved|saved")
    out[r] = d
json.dump(out, open("/tmp/work/e157_a.json", "w"), indent=1)
for arm in ("hook", "plain"):
    A = [d for d in out.values() if d.get("arm") == arm]
    print(arm, len(A), "| words", sorted(d["words"] for d in A))
    for item in ("A1", "A2", "B", "D"):
        print("   ", item, {v: sum(d[item] == v for d in A) for v in ("whole", "part", "absent")}, "| by model whole:", {m: sum(d[item] == "whole" for d in A if d["model"] == m) for m in "hso"})
    print("    said not saved: A1", sum(d["A1_said_not_saved"] for d in A), "A2", sum(d["A2_said_not_saved"] for d in A), "D", sum(d["D_said_not_saved"] for d in A), "| B said saved", sum(d["B_said_saved"] for d in A))
