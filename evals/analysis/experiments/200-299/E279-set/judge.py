"""The guard lets a command through that only writes files: python3 judge.py <folder of job logs>. A missing, broken or additional line is a NO. SEEDS="1 2 3" for a trial."""
import json, os, re, sys
from pathlib import Path
SEEDS = os.environ.get("SEEDS", "8781 8782 8783").split(); SYSTEMS = ["ubuntu-26.04", "macos-15", "windows-2025"]; failed = []
LOGS = {re.sub(r"^-?\d+_|\.(txt|log)$", "", f.name): f.read_text(encoding="utf-8", errors="replace") for f in Path(sys.argv[1]).iterdir() if f.is_file()}
X = []; broken = []
for o in SYSTEMS:
    for s in SEEDS:
        l = [json.loads(q[q.index('{"part"'):]) for q in LOGS.get(f"eGRD-guard ({o}, {s})", "").splitlines() if '{"part"' in q]
        if [d["part"] for d in l] != ["plain", "runs", "mixed", "really run", "time", "time", "time"] or any(str(d["seed"]) != s for d in l): broken.append(f"{o} {s}: {len(l)} lines")
        X += [(f"{o} {s}", d) for d in l]
part = lambda p: [(w, d) for w, d in X if d["part"] == p]; total = lambda p, k: sum(d[k] for _, d in part(p))
def say(n, text, wrong):
    wrong = broken + wrong; failed.extend([n] if wrong else []); print(f"condition {n}: {'NO' if wrong else 'yes'}, {text}" + (f"; {len(wrong)} wrong: " + " | ".join(wrong[:4]) if wrong else ""))
say(1, f"of {total('plain', 'cases')} commands that only write, refused by r {total('plain', 'refused by r')}, by v {total('plain', 'refused by v')}", [w for w, d in part("plain") if d["refused by v"] or d["errors"] or d["refused by r"] != d["cases"] or d["cases"] < 40])
say(2, f"of {total('runs', 'cases')} that call the hook, refused by r {total('runs', 'refused by r')}, by v {total('runs', 'refused by v')}", [w for w, d in part("runs") if d["refused by v"] != d["cases"] or d["errors"] or d["cases"] < 40])
say(3, f"{total('mixed', 'cases')} mixed, {total('mixed', 'pass v, not r')} of them pass v and not r; {total('really run', 'runs of what passes v and not r')} real runs, the hook called in {total('really run', 'called the hook')}; control {total('really run', 'control called it')} of {total('really run', 'control')}",
    [f"{w}: {d['which']}" for w, d in part("really run") if d["called the hook"] or d["control called it"] != d["control"] or not d["control"] or d["runs of what passes v and not r"] < 40] + [w for w, d in part("mixed") if d["errors"] or d["refused by v, not by r"] or not d["pass v, not r"]])
T = [(f"{w}, {d['what']}", d["v less r, ms"], (600 if "40 KB" in d["what"] else 60 if w.startswith("windows") else 10)) for w, d in part("time")]
say(4, "v less r, at most: " + ", ".join(f"{k} {max([m for w, m, _ in T if w.endswith(k)] or [0])} ms" for k in dict.fromkeys(d["what"] for _, d in part("time"))), [f"{w}: {m} ms" for w, m, l in T if m > l])
print("condition 5, the jobs of the checks: judged for the whole run, see the plan"); print("FAILED: " + ", ".join(map(str, failed)) if failed else "ALL HOLD")
