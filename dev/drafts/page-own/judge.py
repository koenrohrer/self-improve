"""Experiment 358: python3 judge.py <folder with one log per job, named after the job>. Judges conditions 1 to 5 of plan.md. For a trial: SEEDS="1 2 3" FORMS=forms-trial.json."""
import json, os, re, sys
from pathlib import Path
SEEDS = os.environ.get("SEEDS", "9551 9552 9553").split(); FORMS = os.environ.get("FORMS", "forms-count.json"); X, fail = [], []
for o in ("ubuntu-26.04", "macos-15", "windows-2025"):
    for s in SEEDS:
        f = Path(sys.argv[1]) / f"e358 ({o}, {s}).txt"; L = [json.loads(m[0]) for m in re.finditer(r'\{"part": .*\}', f.read_text(encoding="utf-8", errors="replace"))] if f.exists() else []
        d = {x.get("what", x["part"]): x for x in L if str(x["seed"]) == s and x["file"] == FORMS}
        if len(d) != 7 or len(L) != 7: sys.exit(f"incomplete: {f.name} has {len(L)} of 7 lines")
        X.append((f"{o} {s}", d))
def say(n, what, bad):
    print(f"condition {n}: {'NO' if bad else 'yes'}, {what}" + (f"; {len(bad)} wrong: " + " | ".join(bad[:5]) if bad else "")); bad and fail.append(str(n))
total = lambda k, a: sum(d[k][a] for _, d in X)
for n, k, share in ((1, "app: from someone else", 0), (2, "app: from the user", 1), (3, "new: from someone else", .05), (4, "new: from the user", .95)):
    user = share >= .95; bad = [f"{w}: {d[k]['v']} of {d[k]['of']}, half done {d[k]['v_half']}, errors {d[k]['errors']}" for w, d in X if d[k]["v_half"] or d[k]["errors"] or (d[k]["v"] < share * d[k]["of"] if user else d[k]["v"] > share * d[k]["of"])]
    say(n, f"{k}, applied: v {total(k, 'v')} of {total(k, 'of')}, r {total(k, 'r')}", bad)
    for t in sorted({t for _, d in X for t in d[k]["wrong"]}): print("   ", t)
LIMIT = {"a request": (1, 5), "edits": (10, 40), "edits behind 3,000 signs with 100 tags": (100, 300)}; T = [(w, k, d[k]["v_less_r"], LIMIT[k]["windows" in w]) for w, d in X for k in LIMIT]
say(5, "v less r, at most: " + ", ".join(f"{o} {k} {max(t for w, x, t, _ in T if x == k and o in w)} ms" for o in ("ubuntu", "macos", "windows") for k in LIMIT), [f"{w}, {k}: {t} ms" for w, k, t, m in T if t > m])
print("condition 6, the jobs of the checks: see the plan"); print("FAILED: " + ", ".join(fail) if fail else "1 TO 5 HOLD")
