#!/usr/bin/env python3
"""Experiment 361: how long the undo of the largest import takes, against the minute after which another session may take the lock over. big.py <plugin b> <plugin v>"""
import os, re, subprocess, sys, tempfile, time
from pathlib import Path
NT = os.name == "nt"; BASH = os.environ.get("TEST_BASH", r"C:\Program Files\Git\bin\bash.exe" if NT else "/bin/bash"); worst = 0
for name, plugin in zip("bv", (Path(x).resolve() for x in sys.argv[1:3])):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        h = Path(t) / "home"; p = Path(t) / "proj"; (h / ".claude").mkdir(parents=True); p.mkdir()
        for i, f in enumerate((".cursorrules", ".cursor/rules/a.mdc", ".cursor/rules/b.mdc", ".github/instructions/x.instructions.md", ".github/copilot-instructions.md")):
            (p / f).parent.mkdir(parents=True, exist_ok=True); (p / f).write_bytes("".join(f"- L{i}x{j} holds for this thing here\n" for j in range(40)).encode())
        def si(*a):
            e = {**{k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}, "HOME": h.as_posix(), "USERPROFILE": str(h), "CLAUDE_PLUGIN_ROOT": plugin.as_posix(), "SELF_IMPROVE_TODAY": "2026-12-08"}
            s = time.time(); o = subprocess.run([BASH, (plugin / "hooks/si.sh").as_posix(), *a], stdin=subprocess.DEVNULL, capture_output=True, env=e, cwd=p).stdout.decode("utf-8", "replace"); return o, time.time() - s
        key = re.findall(r"--list (\d+) --ok", si("import")[0])[-1]; o, a = si("import", "save", "aa", "all", "--list", key, "--ok"); u, b = si("undo"); worst = b
        print(f"{name}: {re.findall('Chosen.*', o)} in {a:.1f} s, undo took back {u.count('Undone: ')} lines in {b:.1f} s", flush=True)
sys.exit(worst > 30)
