# The two controls of the time condition. python3 control.py <draft> <r> <copy of r>: the times part of the draft's own probe, once with v = r and once with v = r and a delay inside the timed call:
# 2 ms (Windows 7, the limit there is 5), for calls with a limit of 10% 15% of r's time. The rest of the probe is not run.
import os, re, statistics, sys, time
draft = sys.argv.pop(1); s = open(f"dev/drafts/{draft}/probe.py", encoding="utf-8").read(); SLOW = False
big = {"guard-gaps": "30 KB of notes", "guard-lastbyte": "30 KB", "own-lastbyte": "40 KB"}[draft]
def slow(a, n, took):
    if SLOW and a == "v" and took["r"]:
        end = time.perf_counter() + (.15 * statistics.median(took["r"]) if big in n else .007 if os.name == "nt" else .002)
        while time.perf_counter() < end: pass
s, k = re.subn(r"(t0 = time\.perf_counter\(\); ask\([^;]*\)); took\[a\]", r"\1; slow(a, n, took); took[a]", s); assert k == 1, k
if draft == "guard-gaps":
    top = s.split("\nOLD = Path(")[0]; fn = re.search(r"\ndef ask\(.*?\n(?=def part)", s, re.S)[0]; part = s[s.index("\nnote = "):]; go = lambda: exec(compile(part, "times", "exec"), globals()); exec(compile(top + "\n" + fn, "probe", "exec"))
else: exec(compile(s.split("\nfor p, f in ((")[0], "probe", "exec")); go = lambda: times()
for SLOW in (False, True): print("CONTROL", "slow" if SLOW else "same", flush=True); go()
