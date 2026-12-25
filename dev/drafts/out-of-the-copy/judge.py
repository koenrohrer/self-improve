"""Conditions 1 to 5 of plan.md: python3 -B judge.py <file with the logs of all jobs>. One line per condition, from the probe's lines alone. A missing or broken line is a NO."""
import json, sys
rows = []
for l in open(sys.argv[1], encoding="utf-8").read().splitlines():
    i = l.find('{"system"')
    if i >= 0:
        try: rows.append(json.loads(l[i:]))
        except ValueError: pass
WANT = {("ubuntu-24.04", "bash", False), ("macos-15", "bash", False), ("macos-15", "bash", True), ("windows-2025", "bash", False), ("windows-2025", "5.1", False), ("windows-2025", "7", False)}
key = lambda r: (r["system"], r["shell"], r["boxed"]); labels = [r for r in rows if "label wrong here" in r]; v = {key(r): r for r in rows if r.get("plugin") == 0}; old = {key(r): r for r in rows if r.get("plugin") == 1}
win = lambda k: k[0].startswith("windows"); changed = {k: r["real project changed"] for k, r in v.items() if r["real project changed"]}; free = [k for k in old if not k[2] and k[1] == "bash"]
C = [("1 every line is there once, and the labels are right", {key(r) for r in labels} == set(v) == set(old) == WANT and len(rows) == 3 * len(WANT) and all(r["cases"] == {"back": 24, "ordinary": 16} and len(r["label wrong here"]) <= (6 if win(key(r)) else 0) for r in labels), {str(key(r)): r["label wrong here"] for r in labels if r["label wrong here"]}),
     ("2 with the repair nothing of the real project, or beside it, is changed", len(v) == len(WANT) and not changed, {str(k): x for k, x in changed.items()} or f"0 of {40 * len(v)} trials"),
     ("3 without it the fault shows: at least 8 of 24 in bash without a sandbox", len(free) == 3 and all(sum(x[0] == "back" for x in old[k]["real project changed"]) >= 8 for k in free), {k[0]: sum(x[0] == "back" for x in old[k]["real project changed"]) for k in free}),
     ("4 right skills: none refused, at most 2 of 16 with more steps untried than without the repair", len(v) == len(WANT) and all(not [x for x in r["refused"] if not (win(k) and k[1] == "bash" and x[0].startswith("link-"))] and len(r["less tried than without the repair"]) <= 2 for k, r in v.items()), {str(k): (r["kept"], r["kept, every step tried"], r["ordinary"], [x[0] for x in r["less tried than without the repair"]]) for k, r in v.items()}),
     ("5 no copy is left behind and nothing is written to stderr", len(v) == len(WANT) and not any(r["copy left"] or r["error text"] for r in v.values()), [(str(k), r["copy left"], r["error text"]) for k, r in v.items() if r["copy left"] or r["error text"]])]
for n, ok, what in C: print("YES" if ok else "NO ", n, "|", what)
sys.exit(not all(c[1] for c in C))
