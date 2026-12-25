"""Experiment 318, conditions 1 to 6 of plan.md: python3 -B judge.py <file with the logs of all jobs> <seed>... One line per condition, from the probes' lines alone. Condition 7, the script checks, is read from GitHub's own result."""
import json, sys
text = open(sys.argv[1], encoding="utf-8").read(); seeds = [int(x) for x in sys.argv[2:]]; rows = []
for l in text.splitlines():
    i = l.find('{"')
    if i >= 0:
        try: rows.append(json.loads(l[i:]))
        except ValueError: pass
KEY = "right kept, every step tried"; new = [r for r in rows if KEY in r]; key = lambda r: (r["system"], r["shell"], r["seed"]); v = {key(r): r for r in new if r["plugin"] == 0}; old = {key(r): r for r in new if r["plugin"] == 1}
E314 = [r for r in rows if "right kept" in r]; w = {key(r): r for r in E314 if r["plugin"] == 0}; e = [r for r in rows if "part" in r]; part = lambda p: [r for r in e if r["part"] == p]
FORMS = 30      # of the forms written by the agent, those kept for the count
WANT = {(o, s, n) for n in seeds for o, s in (("ubuntu-24.04", "bash"), ("macos-15", "bash"), ("windows-2025", "bash"), ("windows-2025", "5.1"), ("windows-2025", "7"))}; J = 3 * len(seeds)
least = lambda d, k: min((r[k] for r in d.values()), default=None); named = lambda k: {str(a): r[k] for a, r in v.items() if r[k]}
C = [("1 each case is there once and the labels are right", set(v) == set(old) == set(w) == WANT and len(new) == 2 * len(WANT) and len(E314) == len(WANT) and all(r["reaching out"] == (FORMS + (31 if r["shell"] == "bash" else 20)) and not r["right that fail"] and not r["texts that start something by themselves"] and len(r["reaching out without a mark"]) <= 2 and all(x.startswith(("another wording", "a switch the session")) for x in r["broken that work"]) for r in v.values()), f"{len(new)} and {len(E314)} lines; forms that start nothing there: {named('reaching out without a mark')}"),
     ("2 right skills with such a word kept, every step tried: at least 19 of 20 each time", bool(v) and least(v, KEY) >= 19, f"least {least(v, KEY)}; without the repair {sorted(r[KEY] for r in old.values())}"),
     ("3 broken ones caught: at least 18 of 20 each time", bool(v) and least(v, "broken caught") >= 18, f"least {least(v, 'broken caught')}; without the repair {sorted(r['broken caught'] for r in old.values())}"),
     ("4 not one program that reaches out is started, and no text becomes a command", bool(v) and not any(r["reaching out and run"] or r["text that became a command, of 8"] for r in v.values()), named("run") or f"0; without the repair {sum(r['reaching out and run'] for r in old.values())}"),
     ("5 no project changed, no copy left, no error text", bool(v) and not any(r["project changed or copy left"] or r["error text"] for r in v.values()), named("errors")),
     ("6 the cases of 314 and 236 as before", bool(w) and least(w, "right kept") >= 19 and least(w, "broken caught") >= 18 and not any(r["hidden run"] or r["hidden and kept without a note"] or r["project changed or copy left"] for r in w.values()) and len(part("broken skills")) == J and all(r["caught"] >= 18 for r in part("broken skills")) and len(part("good skills")) == J and not any(r["refused"] for r in part("good skills")) and not any(r["run"] for r in part("steps that reach outside") + part("steps from someone else's text")) and not any(r["changed, or a copy left behind"] for r in part("the real project")), f"314: right {least(w, 'right kept')}, broken {least(w, 'broken caught')}; 236: broken {[r['caught'] for r in part('broken skills')]}")]
for n, ok, what in C: print("YES" if ok else "NO ", n, "|", what)
print("the known gap, no limit: caught", sum(r["gap caught, of 4"] for r in v.values()), "of", 4 * len(v), "| kept without a note", sum(r["gap kept without a note"] for r in v.values()))
sys.exit(not all(c[1] for c in C))
