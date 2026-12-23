#!/usr/bin/env python3
"""Windows only: does the section "faults" of dev/test_sync.py fail now and then, and who ends then? faults.py <folder> <name> <minutes>
Runs it again and again, three side by side, under watch.py. A line per run, what failed, and how many programs ended with a code of 128 or more, and each one that crashed."""
import json, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
folder, name, end = sys.argv[1], sys.argv[2], time.time() + 60 * float(sys.argv[3]); D = Path(os.environ["RUNNER_TEMP"]); log = D / "faults.jsonl"
subprocess.Popen([sys.executable, str(Path(__file__).with_name("watch.py")), str(log)], creationflags=0x8 | 0x200, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def go(n):
    out = []
    while time.time() < end:
        t = time.time(); p = subprocess.run([sys.executable, "dev/test_sync.py", "faults"], cwd=folder, capture_output=True, text=True, encoding="utf-8", errors="replace"); bad = re.findall(r"FAIL .*\n.*", p.stdout)
        out.append(bool(bad) or p.returncode != 0); print(f"{name} {n} {time.strftime('%H:%M:%S')} {time.time() - t:.0f} s exit {p.returncode}", *bad, sep="\n   ", flush=True)
    return out
with ThreadPoolExecutor(3) as ex: got = sum(ex.map(go, (1, 2, 3)), [])
Path(str(log) + ".stop").write_text(""); time.sleep(1); ends = {}
for l in log.read_text(encoding="utf-8").splitlines():
    if l.endswith("}") and (r := json.loads(l)).get("code") and r["code"] != 259: ends[r["end"], r["from"]] = r
count = {}
for r in ends.values(): count[r["exe"], r["code"]] = count.get((r["exe"], r["code"]), 0) + 1
print("FAULTS", json.dumps({"plugin": name, "runs": len(got), "failed": sum(got)}), "| ended with a code of 128 or more:", {f"{e} {c}": n for (e, c), n in sorted(count.items()) if c >= 128})
for r in ends.values():
    if 0x80000000 <= r["code"] < 0xFFFFFFFF: print("CRASHED", time.strftime("%H:%M:%S", time.gmtime(r["to"])), r["exe"], hex(r["code"]), f"after {r['to'] - r['from']:.2f} s", r["line"][:200])
