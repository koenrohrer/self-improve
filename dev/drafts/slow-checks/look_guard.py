#!/usr/bin/env python3
"""Row 74: how long the two large checks of the guard take, in the released guard and in this one. Usage: look_guard.py GUARD...
With --judge OLD JOIN NEW it judges conditions 1 and 3 of experiment 308 and ends with 1 when one of them does not hold. On Linux condition 1 is told only: the plan asks it of Windows and macOS."""
import json, os, statistics, subprocess, sys, tempfile, time
NT = os.name == "nt"; BASH = r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"
Q = json.dumps({f"k{i}": f'value "quoted" {i}' for i in range(6000)}); KEY = "ghp_" + "aB3dE5fG7hJ9kL1mN3pQ5rS7tU9vW1xY3zA5"
call = lambda text: json.dumps({"tool_name": "Write", "tool_input": {"file_path": "/home/kr/.claude/skills/x/SKILL.md", "content": text}})
JUDGE = sys.argv[1:2] == ["--judge"]; ARMS = sys.argv[1 + JUDGE:]; middle = {}; wrong = 0
print(subprocess.run([BASH, "--version"], capture_output=True, text=True).stdout.split("\n")[0], os.cpu_count(), "cores")
for name, text, deny in (("start alone", "- x", False), ("full of quotes", Q, False), ("key at the end", Q + "\n" + KEY, True)):
    took = {g: [] for g in ARMS}
    with tempfile.TemporaryDirectory() as h:
        for i in range(9):
            for g in took:      # by turns, so that a slow minute of the machine meets both
                t = time.time(); p = subprocess.run([BASH, g], input=call(text), capture_output=True, text=True, env={**os.environ, "HOME": h, "USERPROFILE": h}); took[g].append(time.time() - t)
                if ('"deny"' in p.stdout) != deny: wrong += 1; print("WRONG ANSWER", name, g, p.stdout[:80])
    for g, x in took.items(): middle[name, g] = statistics.median(x); print(f"{name:16} {g:32} median {statistics.median(x):.3f} s, highest {max(x):.3f} s", flush=True)
if JUDGE:
    old, join, new = ARMS
    one = all(middle[n, new] <= 0.75 * middle[n, old] for n in ("full of quotes", "key at the end")); three = all(middle["start alone", new] - middle["start alone", g] <= 0.005 for g in (old, join))
    print("condition 1, at most 0.75 of the time of 0.2.136:", one, "; condition 3, a small call at most 5 ms longer than in either:", three, "; wrong answers:", wrong); sys.exit(not ((one or sys.platform == "linux") and three and not wrong))
