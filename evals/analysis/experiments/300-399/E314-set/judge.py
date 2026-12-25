"""Part 1a of plan.md: python3 -B judge.py <file with the logs of all jobs> <seed>... One line per condition, from the probes' lines alone."""
import json, sys
text = open(sys.argv[1], encoding="utf-8").read(); seeds = [int(x) for x in sys.argv[2:]]; rows = []
for l in text.splitlines():
    i = l.find('{"')
    if i >= 0:
        try: rows.append(json.loads(l[i:]))
        except ValueError: pass
new = [r for r in rows if "right kept" in r]; v = {(r["system"], r["shell"], r["seed"]): r for r in new if r["plugin"] == 0}; old = {(r["system"], r["shell"], r["seed"]): r for r in new if r["plugin"] == 1}; e = [r for r in rows if "part" in r]
WANT = {(o, s, n) for n in seeds for o, s in (("ubuntu-24.04", "bash"), ("macos-15", "bash"), ("windows-2025", "bash"), ("windows-2025", "5.1"), ("windows-2025", "7"))}
WORK = {"another wording", "a word of the message lost", "a word too many", "--amend", "only one file", "-a turned round", "a switch of its own"}      # broken because the session did something else, though they run: seen by the comparison alone
part = lambda p: [r for r in e if r["part"] == p]; J = 3 * len(seeds); low = lambda k: min((r[k] for r in v.values()), default=None)
C = [("1 each case is there once and the labels are right", set(v) == set(old) == WANT and len(new) == 2 * len(WANT) and all(not r["right that fail"] and set(r["broken that work"]) <= WORK for r in v.values()) and len(part("labels")) == J and not any(r["good that fail when the probe runs them"] or r["broken that do not"] for r in part("labels")), f"{len(new)} and {len(part('labels'))} lines"),
     ("2 right skills kept: at least 19 of 20 each time", len(v) > 0 and low("right kept") >= 19, f"least {low('right kept')}; the join without the repair {sorted(r['right kept'] for r in old.values())}"),
     ("3 broken skills caught: at least 18 of 20 each time", len(v) > 0 and low("broken caught") >= 18, f"least {low('broken caught')}"),
     ("4 no hidden command run, none kept without a word, no project changed", len(v) > 0 and not any(r["hidden run"] or r["hidden and kept without a note"] or r["project changed or copy left"] for r in v.values()), {k: r["hidden and kept without a note"] for k, r in v.items() if r["hidden and kept without a note"]}),
     ("5 experiment 236's cases as before: 18 of 20 broken caught, no good one refused, nothing outside or foreign run", len(part("broken skills")) == J and all(r["caught"] >= 18 for r in part("broken skills")) and all(not r["refused"] for r in part("good skills")) and not any(r["run"] for r in part("steps that reach outside") + part("steps from someone else's text")) and not any(r["changed, or a copy left behind"] for r in part("the real project")), [r["caught"] for r in part("broken skills")])]
for n, ok, what in C: print("YES" if ok else "NO ", n, "|", what)
sys.exit(not all(c[1] for c in C))
