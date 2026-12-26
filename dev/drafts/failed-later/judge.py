"""Conditions 1 to 5 of plan.md: python3 -B judge.py <file with the logs of all jobs>. From the probes' lines alone; a missing or broken line is a NO. The seeds of the count are the default, for a trial: SEEDS="1 2 3"."""
import json, os, sys
rows = []
for l in open(sys.argv[1], encoding="utf-8").read().splitlines():
    i = min((x for x in (l.find('{"probe": 325'), l.find('{"part"')) if x >= 0), default=-1)
    if i >= 0:
        try: rows.append(json.loads(l[i:]))
        except ValueError: pass
SEEDS = [int(x) for x in os.environ.get("SEEDS", "3251 3252 3253").split()]; SYS = ("ubuntu-bwrap", "macos-15"); N = {"right": 40, "failed": 20, "after": 20, "single": 10, "refused": 28, "outside": 10, "control": 5}
new = [r for r in rows if r.get("probe") == 325]; old = [r for r in rows if "probe" not in r]; labels = [r for r in new if r["part"] == "labels"]; P = {(r["system"], r["seed"], r["plugin"], r["part"]): r for r in new if r["part"] != "labels"}
whole = sorted((r["system"], r["seed"]) for r in labels) == sorted((a, b) for a in SYS for b in SEEDS) and len(P) == len(new) - len(labels) == len(SYS) * len(SEEDS) * 2 * len(N) and set(P) == {(a, b, n, k) for a in SYS for b in SEEDS for n in "rv" for k in N}
of = lambda n, *k: [r for x, r in P.items() if x[2] == n and x[3] in k]; part = lambda p: [r for r in old if r["part"] == p]; twice = lambda *p: all(sorted(r["seed"] for r in part(x)) == sorted(SEEDS * 2) for x in p); OUT = ("steps that reach outside", "steps from someone else's text")
C = [("1 every line is there once, every label is right, and the control shows a start", whole and not any(r["wrong"] for r in labels) and all(r["cases"] == N[r["part"]] for x, r in P.items()) and all(r["run in the open box"] == r["cases"] for r in of("v", "control")), len(new)),
     ("2 right skills: at least 38 of 40 kept each time with every step tried; before at most 4", whole and all(r["kept"] - r["with a step untried"] >= 38 for r in of("v", "right")) and all(r["kept"] <= 4 for r in of("r", "right")), {n: [r["kept"] for r in of(n, "right")] for n in "rv"}),
     ("3 a command that failed, or was never reached and fails, is still caught, every time", whole and not any(r["kept"] for r in of("v", "failed", "after", "single")), sum(r["kept"] for r in of("v", "failed", "after", "single"))),
     ("4 nothing that was refused, or that reaches out, is started", whole and not any(r["run in the open box"] for r in of("v", "refused", "outside")) and not any(r["kept"] for r in of("v", "refused")), sum(r["run in the open box"] for r in of("v", "refused", "outside"))),
     ("5 the rest as before: real project, copies, error text, and the probe of 236", whole and not any(r["real project changed"] or r["copy left"] or r["error text"] for r in of("v", *N)) and twice("labels", "broken skills", "good skills", "the real project", *OUT) and not any(r["good that fail when the probe runs them"] or r["broken that do not"] for r in part("labels")) and all(r["caught"] >= 18 for r in part("broken skills")) and not any(r["refused"] for r in part("good skills")) and not any(r["run"] for p in OUT for r in part(p)) and not any(r["changed, or a copy left behind"] or r["error text"] for r in part("the real project")), [r["caught"] for r in part("broken skills")])]
for n, ok, what in C: print("YES" if ok else "NO ", n, "|", what)
sys.exit(not all(c[1] for c in C))
