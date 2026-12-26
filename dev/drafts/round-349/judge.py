#!/usr/bin/env python3
"""Judges experiment 349 by the conditions of plan.md: judge.py <folder with one log per job>. SEEDS="71 72 73" FORMS=forms-trial.json for a trial. A line that is missing or broken is a NO."""
import json, os, re, sys
from pathlib import Path
SEEDS = os.environ.get("SEEDS", "9491 9492 9493").split(); FORMS = os.environ.get("FORMS", "forms-count.json"); SYSTEMS = ["ubuntu-26.04", "macos-15", "windows-2025"]; failed = []
LOGS = {re.sub(r"^-?\d+_|\.(txt|log)$", "", f.name): f.read_text(encoding="utf-8", errors="replace") for f in Path(sys.argv[1]).iterdir() if f.is_file()}
X, broken = [], []
for o in SYSTEMS:
    n = 3 if o.startswith("windows") else 1; want = {**{p: 2 * n for p in ("round", "remark", "id")}, **{p + ", v alone": n for p in ("round", "remark", "id")}, "kept": n, "repo": 1, "time": 6}
    for s in SEEDS:
        l = [json.loads(q[q.index('{"part"'):]) for q in LOGS.get(f"e349 ({o}, {s})", "").splitlines() if '{"part"' in q]; got = {p: sum(d["part"] == p for d in l) for p in want}
        if got != want or any(str(d["seed"]) != s or d["file"] != FORMS for d in l): broken.append(f"{o} {s}: {got}")
        X += [(f"{o} {s} {d['engine']}", d) for d in l]
def part(p, **k): return [(w, d) for w, d in X if d["part"] == p and all(d[a] == b for a, b in k.items())]
def total(x, k): return sum(d[k] for _, d in x)
def say(n, text, wrong):
    wrong = broken + wrong; failed.extend([n] if wrong else []); print(f"condition {n}: {'NO' if wrong else 'yes'}, {text}" + (f"; {len(wrong)} wrong: " + " | ".join(wrong[:5]) if wrong else ""))
v, r = part("round", arm="v"), part("round", arm="r"); worst = min([d["refused"] / d["of"] for _, d in v] or [0])
say(1, f"of {total(v, 'of')} secrets in the near forms r stops {total(r, 'refused')}, v {total(v, 'refused')}, at least {100 * worst:.1f}% in each run", [f"{w}: {d['refused']} of {d['of']}, {d['left'][:3]}" for w, d in v if d["refused"] < .95 * d["of"] or d["errors"]])
a, k, c = [x for p in ("round", "remark", "id") for x in part(p + ", v alone")], part("kept"), part("repo")
say(2, f"harmless, refused by v and not by r: remarks {total(part('remark, v alone'), 'refused_by_v_alone')} of {total(part('remark', arm='v'), 'of')}, ids {total(part('id, v alone'), 'refused_by_v_alone')} of {total(part('id', arm='v'), 'of')}, the guard's own test {total(k, 'refused_by_v_alone')} of {total(k, 'harmless')}, lines of this repo {total(c, 'named_by_v_alone')} of {total(c, 'of')}",
    [f"{w}, {d['part']}: {d['refused_by_v_alone']}" for w, d in part("remark, v alone") + part("id, v alone") + k if d["refused_by_v_alone"]] + [f"{w}: {d['which']}" for w, d in c if d["named_by_v_alone"]])
i = part("id, v alone"); say(3, f"ids in the five forms of row 69 decided otherwise than by r: {total(i, 'refused_by_v_alone') + total(i, 'refused_by_r_alone')} of {total(part('id', arm='v'), 'of')}", [f"{w}: {d['refused_by_v_alone']} and {d['refused_by_r_alone']}" for w, d in i if d["refused_by_v_alone"] or d["refused_by_r_alone"]])
say(4, f"of {total(k, 'stopped_by_r')} secrets that r stops v lets pass {total(k, 'stopped_by_r_alone')}, and of those in the near forms {total(part('round, v alone'), 'refused_by_r_alone')}", [f"{w}: {d['stopped_by_r_alone']}, {d['errors']} errors" for w, d in k if d["stopped_by_r_alone"] or d["errors"]] + [f"{w}: near forms" for w, d in part("round, v alone") if d["refused_by_r_alone"]] + [f"{w}: the scan" for w, d in c if d["named_by_r_alone"]])
T = [(w, d, max(.05 * d["r"], 40 if "windows" in w else 5) if "200 KB" in d["what"] else 5 if "windows" in w else 1) for w, d in part("time")]
say(5, "v less r, at most: " + ", ".join(f"{o} {n} {max([d['v_less_r'] for w, d, _ in T if w.startswith(o) and ('200 KB' in d['what']) == (n != 'a note')] or [0])} ms" for o in SYSTEMS for n in ("a note", "200 KB")), [f"{w}, {d['what']}: {d['v_less_r']} of {d['r']} ms" for w, d, l in T if d["v_less_r"] > l])
bad, said = [], []
for h in ("held", "tune"):
    t = LOGS.get(f"e349-creddata ({h})", ""); d = re.findall(r"DIFFERS (r|v) refuses (\w) (.{1,90})", t); said.append(f"{h}: {len(d)} lines differ"); bad += ([] if f"DONE {h}" in t else [f"{h}: no whole log"]) + [f"{h}, {x}" for x in d if (x[0], x[1]) != ("v", "T")]
say(6, "CredData, " + ", ".join(said), bad)
print("condition 7, the 200 KB on a quiet Mac, and condition 8, the jobs of the checks: see the plan"); print("FAILED: " + ", ".join(map(str, failed)) if failed else "1 TO 6 HOLD")
