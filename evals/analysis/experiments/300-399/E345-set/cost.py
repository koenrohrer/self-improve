#!/usr/bin/env python3
"""What one more hook costs at an edit in a folder named rules, with CLAUDE_CONFIG_DIR unset and set (experiment 329). python3 cost.py <plugin folder>"""
import json, os, statistics, subprocess, sys, tempfile, time
NT = os.name == "nt"; BASH = r"C:\Program Files\Git\bin\bash.exe" if NT else "bash"      # on Windows the bare name is the one for Linux programs
P = os.path.abspath(sys.argv[1]).replace("\\", "/"); h = tempfile.mkdtemp().replace("\\", "/"); os.makedirs(h + "/work/rules"); keep = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")} if NT else {"PATH": os.environ["PATH"]}
base = {**keep, "HOME": h, "USERPROFILE": h, "CLAUDE_PLUGIN_ROOT": P}
c = next(k["command"] for g in json.load(open(P + "/hooks/hooks.json"))["hooks"]["PreToolUse"] if g["matcher"] == "Write" for k in g["hooks"] if k["if"] == "Write(//**/rules/**)")
pay = json.dumps({"session_id": "x", "cwd": h, "tool_name": "Write", "tool_input": {"file_path": h + "/proj/src/rules/a.py", "content": "x = 1\n" * 200}}); r = {"an empty shell": [], "unset": [], "set": []}
for _ in range(100):
    for k, cmd, e in ("an empty shell", "exit 0", base), ("unset", c, base), ("set", c, {**base, "CLAUDE_CONFIG_DIR": h + "/work"}):
        t = time.perf_counter(); q = subprocess.run([BASH, "-c", cmd], input=pay, env=e, capture_output=True, text=True); r[k].append((time.perf_counter() - t) * 1e3); assert q.returncode == 0 and not q.stdout, q
for k, v in r.items(): print(f"{k}: median {statistics.median(v):.1f} ms, slowest of {len(v)} {max(v):.1f}")
d = statistics.median(r["unset"]) - statistics.median(r["an empty shell"]); print(f"unset costs {d:.1f} ms more than an empty shell"); sys.exit(d > 2)
