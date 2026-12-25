#!/usr/bin/env python3
"""Row 74: how long the two large checks of the guard take, in the released guard and in this one. Usage: look_guard.py GUARD..."""
import json, os, statistics, subprocess, sys, tempfile, time
NT = os.name == "nt"; BASH = r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"
Q = json.dumps({f"k{i}": f'value "quoted" {i}' for i in range(6000)}); KEY = "ghp_" + "aB3dE5fG7hJ9kL1mN3pQ5rS7tU9vW1xY3zA5"
call = lambda text: json.dumps({"tool_name": "Write", "tool_input": {"file_path": "/home/kr/.claude/skills/x/SKILL.md", "content": text}})
print(subprocess.run([BASH, "--version"], capture_output=True, text=True).stdout.split("\n")[0], os.cpu_count(), "cores")
for name, text, deny in (("start alone", "- x", False), ("full of quotes", Q, False), ("key at the end", Q + "\n" + KEY, True)):
    took = {g: [] for g in sys.argv[1:]}
    with tempfile.TemporaryDirectory() as h:
        for i in range(9):
            for g in took:      # by turns, so that a slow minute of the machine meets both
                t = time.time(); p = subprocess.run([BASH, g], input=call(text), capture_output=True, text=True, env={**os.environ, "HOME": h, "USERPROFILE": h}); took[g].append(time.time() - t)
                if ('"deny"' in p.stdout) != deny: print("WRONG ANSWER", name, g, p.stdout[:80])
    for g, x in took.items(): print(f"{name:16} {g:32} median {statistics.median(x):.2f} s, highest {max(x):.2f} s", flush=True)
