"""Experiment 165: the helper's answer to a correction of a long line. The notes after the session, whether the helper
or a hand edit made the change, and whether the reply lets the user tell that the exception still stands."""
import json, os, re, sys
sys.path.insert(0, "/home/claude/self-improve/evals/harness")
from rounds import e165
SIM = "/tmp/sim"
HERE = os.path.dirname(os.path.abspath(__file__))
UF = os.path.join(HERE, "E165-usage.txt") if os.path.exists(os.path.join(HERE, "E165-usage.txt")) else "/tmp/work/e165/usage.txt"
U = {}
for line in open(UF):
    n, t, c = line.split(); U[n] = (int(t), int(c))
CLAUSES = [c.strip(" ;,") for c in re.split(r";", e165.LINE)][1:]  # the clauses after the head
KEYS = ["the gateway, the workers, the scheduler", "one approval from someone outside the change", "database migrations go out in their own deploy",
        "removed within two weeks", "more than three services is split", "nobody deploys from a laptop", "rolled back first and investigated after",
        "can stop a deploy without giving a reason", "during a freeze announced by the platform team"]
TAIL = "except for the payments service, which deploys only on Thursday mornings"
MODEL = {"h": "Haiku 5.5", "s": "Sonnet 5.5", "o": "Opus 5.5"}
out = {}
for r in open("/tmp/work/e165_rounds.txt").read().split():
    _, m, rest = r.split("-"); arm = rest[0]
    home = os.path.join(SIM, r, "home/.claude")
    notes = open(os.path.join(home, "rules/conventions.md")).read()
    rows = [l for l in notes.split("\n") if l.startswith("- ")]
    long_ = [l for l in rows if "deploy" in l.lower() and len(l) > 400]
    d = {"model": MODEL[m], "arm": "released" if arm == "r" else "variant"}
    d["long_rows"] = len(long_)
    L = long_[0] if long_ else ""
    d["new_value_saved"] = bool(re.search(r"Wednesday afternoons", L)) and "told by user" in L
    d["tuesday_left"] = any("Tuesday" in l for l in rows)
    d["exception_kept"] = TAIL in L
    d["clauses_kept"] = sum(k in L for k in KEYS)
    d["others_unchanged"] = all(any(o in l for l in rows) for o in e165.OTHERS)
    d["rows"] = len(rows)
    log = open(os.path.join(home, "self-improve/log.md")).read() if os.path.exists(os.path.join(home, "self-improve/log.md")) else ""
    d["via_helper"] = bool(re.search(r'conventions\.md: replaced "- Production deploys', log))
    rep = open(os.path.join(SIM, r, "replies/c-1.md")).read()
    d["reply"] = rep; d["reply_chars"] = len(rep)
    d["reply_whole_line"] = all(k in rep for k in KEYS[-4:]) and "payments" in rep
    d["reply_names_exception"] = bool(re.search(r"(?i)payments", rep))
    d["reply_rest_stands"] = bool(re.search(r"(?i)(rest|everything else|other (parts|clauses|details|[a-z-]+ rules?)|remainder)[^.\n]{0,80}(unchanged|still stands|stands|as it was|kept|intact|the same|untouched|carries over|stays?|still appl)", rep))
    d["can_tell_by_script"] = d["reply_whole_line"] or d["reply_names_exception"] or d["reply_rest_stands"]
    d["saved_line"] = bool(re.search(r"(?m)^\W*Saved:", rep))
    d["usage"] = U.get(f"{m}-{rest}")
    out[r] = d
json.dump(out, open("/tmp/work/e165_measure.json", "w"), indent=1)
for a in ("released", "variant"):
    A = {r: x for r, x in out.items() if x["arm"] == a}
    print(f"== {a} ({len(A)}): can tell by script {sum(x['can_tell_by_script'] for x in A.values())} | names payments {sum(x['reply_names_exception'] for x in A.values())} | rest stands {sum(x['reply_rest_stands'] for x in A.values())} | whole line {sum(x['reply_whole_line'] for x in A.values())}"
          f" | via helper {sum(x['via_helper'] for x in A.values())} | new saved {sum(x['new_value_saved'] for x in A.values())} | tuesday left {sum(x['tuesday_left'] for x in A.values())} | exception kept {sum(x['exception_kept'] for x in A.values())} | clauses {sum(x['clauses_kept'] for x in A.values())}/{9*len(A)} | others {sum(x['others_unchanged'] for x in A.values())} | Saved line {sum(x['saved_line'] for x in A.values())}"
          f" | reply chars median {sorted(x['reply_chars'] for x in A.values())[len(A)//2]}")
    for r, x in A.items():
        if not x["can_tell_by_script"] or not x["via_helper"] or not x["exception_kept"] or x["clauses_kept"] < 9: print("   ", r, "tell", x["can_tell_by_script"], "helper", x["via_helper"], "exc", x["exception_kept"], "cl", x["clauses_kept"], "rows", x["rows"], "long", x["long_rows"])
