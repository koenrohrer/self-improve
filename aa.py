# r, v and q (a copy of r) in turn, every time printed, with the calls of the probes of 254 and 256. python3 aa2.py 254|256 <r> <v> <q>
import json, os, re, sys, time
which, q = sys.argv.pop(1), sys.argv.pop(3)
if which == "254":
    s = open("dev/drafts/guard-gaps/probe.py", encoding="utf-8").read(); top = s.split("\nOLD = Path(")[0]; fn = re.search(r"\ndef ask\(.*?\n(?=def part)", s, re.S)[0]; calls = re.search(r"\nnote = .*?\n(?=ms = \{\})", s, re.S)[0]
    exec(compile(top + "\n" + fn + calls, "probe", "exec")); ARMS["q"] = (Path(q).resolve() / "hooks/secret-guard.sh").as_posix(); run = lambda a, c: ask(ARMS[a], c[0], c[1], path=c[2])
else:
    s = open("dev/drafts/guard-lastbyte/probe.py", encoding="utf-8").read(); head = s.split("\nfor p, f in ((")[0]; body = re.search(r"\ndef times\(\):\n(.*?)    ms = \{\}", s, re.S)[1]
    exec(compile(head, "probe", "exec")); exec(compile("\n".join(l[4:] for l in body.splitlines()), "calls", "exec")); CALLS = calls; ARMS["q"] = Path(q).resolve() / "hooks"; run = lambda a, c: ask(a, c[1], BARE, c[0], c[2])
ORDER = ["rvq", "qrv", "vqr", "qvr", "vrq", "rqv"]
for n, c in CALLS.items():
    took = {a: [] for a in ARMS}
    for i in range(126):
        for a in ORDER[i % 6]: t0 = time.perf_counter(); run(a, c); took[a].append(round(1000 * (time.perf_counter() - t0), 2))
    print(json.dumps({"part": "raw", "call": n, **took}), flush=True)
