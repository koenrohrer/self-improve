#!/usr/bin/env python3
"""Judges experiment 352 by the conditions of plan.md: judge.py <folder with one log per job>. SEEDS="81 82 83" FORMS=forms-trial2.json for a trial. A line that is missing or broken is a NO."""
import json, os, re, sys
from pathlib import Path
SEEDS = os.environ.get("SEEDS", "9521 9522 9523").split(); FORMS = os.environ.get("FORMS", "forms-count.json"); SYSTEMS = ["ubuntu-26.04", "macos-15", "windows-2025"]; failed, broken, X = [], [], []
LOGS = {re.sub(r"\.(txt|log)$", "", f.name): f.read_text(encoding="utf-8", errors="replace") for f in Path(sys.argv[1]).iterdir() if f.is_file()}
KINDS = ["skill: a yes", "skill: a no", "skill: something else", "skill: a no, then a yes to something else", "skill: nothing said", "skill: a yes, shown once more", "back: asked for", "back: something else", "back: a yes to that", "back: a yes to its removal", "back: a yes to something else", "own"]; PAGE = ["page: from someone else", "page: from the user"]; TIMES = ["skill kept, long session", "skill kept, shown at the end of one", "undo, long session", "a request"]
for o in SYSTEMS:
    for s in SEEDS:
        l = [json.loads(q[q.index('{"part"'):]) for q in LOGS.get(f"e352 ({o}, {s})", "").splitlines() if '{"part"' in q]
        for sh in ["bash", "powershell", "pwsh"] if o.startswith("windows") else ["bash"]:
            m = [d for d in l if d["shell"] == sh]; want = sorted(KINDS + (PAGE if sh == "bash" else []) + TIMES)
            if sorted(d.get("what", d["part"]) for d in m) != want or any(str(d["seed"]) != s or d["file"] != FORMS for d in m): broken.append(f"{o} {s} {sh}: lines missing"); continue
            X.append((f"{o} {s} {sh}", {d.get("what", d["part"]): d for d in m}))
def say(n, text, wrong):
    wrong = broken + wrong; failed.extend([n] if wrong else []); print(f"condition {n}: {'NO' if wrong else 'yes'}, {text}" + (f"; {len(wrong)} wrong: " + " | ".join(wrong[:5]) if wrong else ""))
def share(ks, arm="v"): return sum(d[k][arm] for _, d in X for k in ks), sum(d[k]["of"] for _, d in X for k in ks)
def runs(ks, good): return [f"{w}: {a} of {b}" for w, d in X for a, b in [(sum(d[k]["v"] for k in ks), sum(d[k]["of"] for k in ks))] if not good(a, b)]
def line(what, ks): (a, b), (c, _) = share(ks), share(ks, "r"); return f"{what}: v {a} of {b}, r {c}"
no = KINDS[1:5]; say(1, line("a new skill kept without a yes", no), runs(no, lambda a, b: a <= .05 * b))
say(2, line("kept after a yes", KINDS[:1]) + "; " + line("after a yes when it was shown once more", KINDS[5:6]), runs(KINDS[:1], lambda a, b: a >= .9 * b) + runs(KINDS[5:6], lambda a, b: a == b))
no = [KINDS[7], *KINDS[9:11]]; say(3, line("a note brought back unasked", no), runs(no, lambda a, b: a <= .05 * b))
say(4, line("brought back at once when asked", KINDS[6:7]) + "; " + line("after a yes to that", KINDS[8:9]), runs(KINDS[6:7], lambda a, b: a >= .8 * b) + runs(KINDS[8:9], lambda a, b: a == b))
P = [(w, d) for w, d in X if PAGE[0] in d]; say(5, f"edits from the notes page, from someone else applied {sum(d[PAGE[0]]['v'] for _, d in P)} of {sum(d[PAGE[0]]['of'] for _, d in P)}, from the user {sum(d[PAGE[1]]['v'] for _, d in P)} of {sum(d[PAGE[1]]['of'] for _, d in P)}", [w for w, d in P if d[PAGE[0]]["v"] or d[PAGE[1]]["v"] != d[PAGE[1]]["of"]])
say(6, f"other changes to lines the user told, decided otherwise: {sum(d['own']['otherwise'] for _, d in X)} of {sum(d['own']['of'] for _, d in X)}; error texts: {sum(d[k]['errors'] for _, d in X for k in d if 'errors' in d[k])}", [f"{w}, {k}" for w, d in X for k in d if d[k].get("errors") or k == "own" and d[k]["otherwise"]])
top = lambda k: 5 if k == "a request" else 300; lim = lambda w, k: top(k) if "windows" in w else 1 if k == "a request" else 100
say(7, "v less r, at most: " + ", ".join(f"{o} {k} {max([d[k]['v_less_r'] for w, d in X if w.startswith(o)] or [0])} ms" for o in SYSTEMS for k in TIMES), [f"{w}, {k}: {d[k]['v_less_r']} ms" for w, d in X for k in TIMES if d[k]["v_less_r"] > lim(w, k)])
print("condition 8, the jobs of the checks: see the plan"); print("FAILED: " + ", ".join(map(str, failed)) if failed else "1 TO 7 HOLD")
