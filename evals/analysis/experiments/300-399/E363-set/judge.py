"""Experiment 363: python3 judge.py <folder with one log per job, named after the job>. Judges conditions 1 to 7 of plan.md. For a trial: SEEDS="1 2 3"."""
import json, os, re, sys
from pathlib import Path
SEEDS = os.environ.get("SEEDS", "9631 9632 9633").split(); X, fail = [], []
K = ["up to 4,000 signs", "4,000 to 19,000", "4,000 to 19,000, plain text without a tag", "20,500 to 60,000", "200,000 to 500,000", "someone else, 4,000 to 19,000", "sent by Claude Code, any length", "the key of another page, over 20,500"]
T = {"a request": (1, 5), "a request of 500,000 signs without edits": (30, 100), "edits behind 18,500 signs full of tags": None, "edits behind 15,000 signs of prose": None}; T12 = ["12 edits behind 18,500 signs full of tags", "12 edits behind 15,000 signs of prose"]
for o in ("ubuntu-26.04", "macos-15", "windows-2025"):
    for s in SEEDS:
        f = Path(sys.argv[1]) / f"e363 ({o}, {s}).txt"; L = [json.loads(m[0]) for m in re.finditer(r'\{"part": .*\}', f.read_text(encoding="utf-8", errors="replace"))] if f.exists() else []
        d = {x.get("what", x["part"]): x for x in L if str(x["seed"]) == s}
        if set(d) != {*K, *T, *T12} or len(L) != len(d): sys.exit(f"incomplete: {f.name} has {len(L)} of {len(K) + len(T) + len(T12)} lines")
        X.append((f"{o} {s}", d))
def say(n, what, bad):
    print(f"condition {n}: {'NO' if bad else 'yes'}, {what}" + (f"; {len(bad)} wrong: " + " | ".join(bad[:6]) if bad else "")); bad and fail.append(str(n))
for n, ks in ((1, K[:3]), (2, K[3:5]), (3, K[5:6]), (4, K[6:])):
    say(n, "; ".join(f"{k}: right with v {sum(d[k]['v'] for _, d in X)} of {sum(d[k]['of'] for _, d in X)}, r {sum(d[k]['r'] for _, d in X)}" for k in ks), [f"{w}, {k}: {d[k]['v']} of {d[k]['of']}, errors {d[k]['errors']} {d[k]['wrong'][:2]}" for w, d in X for k in ks if d[k]["v"] != d[k]["of"] or d[k]["errors"]])
S = ("ubuntu", "macos", "windows")
say(5, "v less r, at most: " + ", ".join(f"{o} {k} {max(d[k]['v_less_r'] for w, d in X if o in w)} ms" for o in S for k in T if T[k]), [f"{w}, {k}: {d[k]['v_less_r']} ms" for w, d in X for k in T if T[k] and d[k]["v_less_r"] > T[k]["windows" in w]])
say(6, "the longest call with v: " + ", ".join(f"{o} {k} {max(d[k]['v_longest'] for w, d in X if o in w)} ms" for o in S for k in T if not T[k]), [f"{w}, {k}: {d[k]['v_longest']} ms" for w, d in X for k in T if not T[k] and d[k]["v_longest"] > 4000])
say(7, "12 edits at once, ended after 5 s: " + ", ".join(f"{o} {k[9:]} {max(d[k]['v_longest'] for w, d in X if o in w)} ms" for o in S for k in T12), [f"{w}, {k}: {d[k]['v_cut_off']} cut off" for w, d in X for k in T12 if d[k]["v_cut_off"]])
print("condition 8, the messages of 358, and condition 9, the jobs of the checks: see the plan"); print("FAILED: " + ", ".join(fail) if fail else "1 TO 7 HOLD")
