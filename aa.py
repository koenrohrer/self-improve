# r, v and q (a copy of r) in turn, every time printed. python3 aa.py <r> <v> <q>, SEED
import re, statistics, sys, time, json
src = open("dev/drafts/own-lastbyte/probe.py", encoding="utf-8").read(); q = sys.argv.pop(3)
head = src.split("\nfor p, f in ((")[0]
exec(compile(head, "probe.py", "exec"))
ARMS["q"] = Path(q).resolve()
print("ARMS", {k: str(v) for k, v in ARMS.items()}, flush=True)
code = re.search(r"calls = (\{.*?\}); ms = \{\}", head, re.S)[1]
h = home("t\u00e1", "\u00e1"); g = h.as_posix() + "/.claude/rules/gateway.md"; calls = eval(code)
ORDER = ["rvq", "qrv", "vqr", "qvr", "vrq", "rqv"]
for n, t in calls.items():
    took = {a: [] for a in ARMS}
    for i in range(48 if "40 KB" in n else 126):
        for a in ORDER[i % 6]: t0 = time.perf_counter(); ask(a, h, t, {}); took[a].append(round(1000 * (time.perf_counter() - t0), 2))
    print(json.dumps({"part": "raw", "call": n, **took}), flush=True)
