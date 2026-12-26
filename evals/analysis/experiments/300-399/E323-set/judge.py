"""Conditions 1 to 6 of plan.md: python3 -B judge.py <file with the logs of all jobs>. One line per condition, from the probes' lines alone. A missing or broken line is a NO."""
import json, sys
rows = []
for l in open(sys.argv[1], encoding="utf-8").read().splitlines():
    i = min((x for x in (l.find('{"system"'), l.find('{"part"')) if x >= 0), default=-1)
    if i >= 0:
        try: rows.append(json.loads(l[i:]))
        except ValueError: pass
BOX = {("ubuntu-bwrap", "bash"), ("macos-15", "bash")}; WANT = BOX | {("ubuntu-24.04", "bash"), ("windows-2025", "bash"), ("windows-2025", "5.1"), ("windows-2025", "7")}
key = lambda r: (r["system"], r["shell"]); mine = [r for r in rows if "system" in r]; labels = {key(r): r for r in mine if "label wrong here" in r}; v = {key(r): r for r in mine if r.get("plugin") == 0}; old = {key(r): r for r in mine if r.get("plugin") == 1}; win = lambda k: k[0].startswith("windows")
part = lambda p: [r for r in rows if r.get("part") == p]; SEEDS = [3231, 3231, 3232, 3232, 3233, 3233]; all_of = lambda *p: all(sorted(r["seed"] for r in part(x)) == SEEDS for x in p); back = lambda r: sum(x[0] == "back" for x in r["real project changed"])
OUT = ("steps that reach outside", "steps from someone else's text"); there = set(v) == set(old) == set(labels) == WANT and len(mine) == 3 * len(WANT)
C = [("1 every line is there once, and the labels are right", there and all(r["cases"] == {"back": 24, "ordinary": 16} and len(r["label wrong here"]) <= (8 if win(k) else 2) for k, r in labels.items()), {str(k): r["label wrong here"] for k, r in labels.items() if r["label wrong here"]}),
     ("2 with the change nothing of the real project, or beside it, is changed", there and not any(r["real project changed"] for r in v.values()), {str(k): r["real project changed"] for k, r in v.items() if r["real project changed"]} or f"0 of {40 * len(v)} trials"),
     ("3 without it the fault shows where there is no sandbox: at least 8 of 24", there and all(back(old[k]) >= 8 for k in (("ubuntu-24.04", "bash"), ("windows-2025", "bash"))), {str(k): back(r) for k, r in old.items()}),
     ("4 right skills: none refused; with a sandbox at most 2 of 16 with more steps untried, without one all kept and none tried", there and all(not r["refused"] and r["kept"] == r["ordinary"] and (len(r["less tried than without the repair"]) <= 2 if k in BOX else r["kept, every step tried"] == 0) for k, r in v.items()), {str(k): (r["kept"], r["kept, every step tried"], r["ordinary"]) for k, r in v.items()}),
     ("5 with a sandbox broken skills are caught, 18 of 20 each time, no good one refused, nothing run that reaches out", all_of("labels", "broken skills", "good skills", "the real project", *OUT) and not any(r["good that fail when the probe runs them"] or r["broken that do not"] for r in part("labels")) and all(r["caught"] >= 18 for r in part("broken skills")) and not any(r["refused"] for r in part("good skills")) and not any(r["run"] for p in OUT for r in part(p)) and not any(r["changed, or a copy left behind"] for r in part("the real project")), [r["caught"] for r in part("broken skills")]),
     ("6 no copy is left behind and nothing is written to stderr", there and not any(r["copy left"] or r["error text"] for r in v.values()) and not any(r["error text"] for r in part("the real project")), [(str(k), r["copy left"], r["error text"]) for k, r in v.items() if r["copy left"] or r["error text"]])]
for n, ok, what in C: print("YES" if ok else "NO ", n, "|", what)
sys.exit(not all(c[1] for c in C))
