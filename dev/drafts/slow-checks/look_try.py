#!/usr/bin/env python3
"""Row 75: the check that once got no answer, again and again beside a busy machine, with the exit code. Usage: look_try.py MINUTES WORKERS [ROOT [TEST...]]: of the copy ROOT, with those test files of it running beside it all the time.
It needs a dev/test_try.py from before its checks ran in sections (up to 0.2.136): a newer one runs all its checks in place of this."""
import collections, json, os, subprocess, sys, threading, time
from pathlib import Path
ROOT = Path(sys.argv[3] if len(sys.argv) > 3 else Path(__file__).resolve().parents[3]).resolve()
src = (ROOT / "dev/test_try.py").read_text(encoding="utf-8")
ns = {"__file__": str(ROOT / "dev/test_try.py")}; exec(src[:src.index("b = Box().ran(*RUN).draft(GOOD); was")], ns)      # its Box, without its checks
Box, RUN, GOOD, W = (ns[k] for k in ("Box", "RUN", "GOOD", "W")); real = subprocess.run; codes = threading.local()
def run(a, *k, **kw):
    t = time.time(); p = real(a, *k, **kw)
    if "try-skill" in a: codes.last = (p.returncode, round(time.time() - t, 1))
    return p
ns["subprocess"].run = run
end = time.time() + 60 * float(sys.argv[1]); seen = collections.Counter(); odd = []; took = []
def work():
    while time.time() < end:
        try: b = Box().ran(*RUN).draft(GOOD[:4] + ["Check: `make chekc`"]); o = b.run(*W)
        except Exception as e: seen["the test itself failed: " + type(e).__name__] += 1; continue
        good = "step 5 is not what worked" in o; took.append(codes.last[1]); seen["as it should be" if good else "no word" if not o and not b.err else "something else"] += 1
        if not good: odd.append((time.strftime('%H:%M:%S'), codes.last, o[:300], b.err[:600], b.left()))
def beside(name):
    while time.time() < end:
        p = real([sys.executable, "-B", str(ROOT / "dev" / name)], capture_output=True, text=True, encoding="utf-8", errors="replace"); fails = [l[:300] for l in p.stdout.split("\n") if l.startswith("FAIL")]
        print(time.strftime("%H:%M:%S"), name, p.returncode, fails, flush=True)
for name in sys.argv[4:]: threading.Thread(target=beside, args=(name,)).start()
ts = [threading.Thread(target=work) for _ in range(int(sys.argv[2]))]; [t.start() for t in ts]; [t.join() for t in ts]
print(dict(seen), "seconds: middle", sorted(took)[len(took) // 2], "highest", max(took))
for x in odd[:40]: print(json.dumps(x))
