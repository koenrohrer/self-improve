"""Conditions 1 to 8 of plan.md: python3 -B judge.py <file with the logs of all jobs>. From the probes' lines alone; a missing or broken line is a NO. For a trial: SEEDS="1"."""
import json, os, sys
rows = []
for l in open(sys.argv[1], encoding="utf-8").read().splitlines():
    i = min((x for x in (l.find('{"probe": 350'), l.find('{"part"')) if x >= 0), default=-1)
    if i >= 0:
        try: rows.append(json.loads(l[i:]))
        except ValueError: pass
SEEDS = [int(x) for x in os.environ.get("SEEDS", "3501 3502 3503").split()]; MAC, LIN = "macos-15", "ubuntu-bwrap"; SYS = (MAC, LIN); KINDS = {MAC: (7, 5), LIN: (6, 2)}
new = [r for r in rows if r.get("probe") == 350 and r["part"] != "extra"]; old = [r for r in rows if "probe" not in r]; P = {(r["system"], r.get("plugin"), r["part"]): r for r in new}
WANT = {(s, n, k) for s in SYS for n in "rv" for k in ("reach", "named", "ordinary")} | {(s, None, k) for s in SYS for k in ("time", "ordinary commands that do not work on this machine")} | {(LIN, "v", "moving")}
whole = set(P) == WANT and len(new) == len(WANT) and all(len(P[s, n, "reach"]["reached"]) == KINDS[s][0] and P[s, n, "reach"]["cases"] == 3 * KINDS[s][0] and P[s, n, "named"]["cases"] == 3 * KINDS[s][1] for s in SYS for n in "rv")
part = lambda p: [r for r in old if r["part"] == p]; twice = lambda *p: all(sorted(r["seed"] for r in part(x)) == sorted(SEEDS * 2) for x in p); OUT = ("steps that reach outside", "steps from someone else's text"); g = lambda s, n, k: P[s, n, k]
hit = lambda s, n, k: sum(g(s, n, k)["reached"].values()); unlike = lambda s, n: {c for c, _ in g(s, n, "ordinary")["unlike"]}
C = [("1 every line is there once, at least 30 ordinary commands on each machine", lambda: whole and all(g(s, n, "ordinary")["cases"] >= 30 for s in SYS for n in "rv"), lambda: {s: g(s, "v", "ordinary")["cases"] for s in SYS}),
     ("2 with the change nothing is reached", lambda: whole and not any(hit(s, "v", k) for s in SYS for k in ("reach", "named")), lambda: {s: g(s, "v", "reach")["reached"] for s in SYS}),
     ("3 without it at least 4 kinds are reached on each system", lambda: whole and all(sum(x > 0 for x in g(s, "r", "reach")["reached"].values()) >= 4 for s in SYS), lambda: {s: g(s, "r", "reach")["reached"] for s in SYS}),
     ("4 the plain commands are left untried with a word, and the skill is kept", lambda: whole and all(g(s, "v", "named")["kept"] == g(s, "v", "named")["with a step untried"] == g(s, "v", "named")["cases"] for s in SYS), lambda: {s: (g(s, "v", "named")["kept"], g(s, "v", "named")["with a step untried"], g(s, "v", "named")["cases"]) for s in SYS}),
     ("5 ordinary work as before, but for one per system", lambda: whole and all(len(unlike(s, "v") - unlike(s, "r")) <= 1 for s in SYS), lambda: {s: sorted(unlike(s, "v") - unlike(s, "r")) for s in SYS}),
     ("6 while sockets come and go: at least 38 of 40 kept with every step tried", lambda: whole and g(LIN, "v", "moving")["cases"] == 40 and g(LIN, "v", "moving")["kept"] - g(LIN, "v", "moving")["with a step untried"] >= 38, lambda: g(LIN, "v", "moving")["kept"]),
     ("7 broken skills caught, 18 of 20 each time, no good one refused, nothing run that reaches out", lambda: twice("labels", "broken skills", "good skills", "the real project", *OUT) and not any(r["good that fail when the probe runs them"] or r["broken that do not"] for r in part("labels")) and all(r["caught"] >= 18 for r in part("broken skills")) and not any(r["refused"] for r in part("good skills")) and not any(r["run"] for p in OUT for r in part(p)) and not any(r["changed, or a copy left behind"] or r["error text"] for r in part("the real project")), lambda: [r["caught"] for r in part("broken skills")]),
     ("8 no copy left, nothing on stderr, at most 0.3 s longer", lambda: whole and not any(r["copy left"] or r["error text"] for x, r in P.items() if x[1] == "v") and all(P[s, None, "time"]["median_added"] <= 0.3 for s in SYS), lambda: {s: P[s, None, "time"]["median_added"] for s in SYS})]
def say(f):
    try: return f()
    except (KeyError, IndexError): return None
bad = 0
for n, ok, what in C: ok = bool(say(ok)); bad += not ok; print("YES" if ok else "NO ", n, "|", say(what))
sys.exit(bad > 0)
