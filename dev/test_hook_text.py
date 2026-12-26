#!/usr/bin/env python3
"""The hook commands are one text for two shells (see the description in plugin/hooks/hooks.json). Run: python3 dev/test_hook_text.py
Every shell here has to give the same output and exit code for the whole text as for its part for bash alone, with the plugin there and with it gone.
What PowerShell does with it is checked in dev/test_windows.py."""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
PLUGIN = Path(os.environ.get("SI_PLUGIN") or Path(__file__).resolve().parent.parent / "plugin")
OPEN, CLOSE = 'echo "\\" <# " >/dev/null\n', "\nexit\n: <<'PS'\n#> > $null"
if os.name == "nt": SHELLS = [[r"C:\Program Files\Git\bin\bash.exe", "-c"], [r"C:\Program Files\Git\bin\sh.exe", "-c"]]
else: SHELLS = [[p, "-c"] for p in map(shutil.which, ("sh", "bash", "dash", "zsh")) if p]
SECRET = "token: 8f14e45fceea167a" "5a36dedd4bea2543"
ONLY_SET = '[ -n "$CLAUDE_CONFIG_DIR" ] || exit 0\n'      # a text for the folder that variable names: silent without it, and with it a key there is stopped
n = bad = 0
for event, groups in json.loads((PLUGIN / "hooks/hooks.json").read_text(encoding="utf-8"))["hooks"].items():
    for text in dict.fromkeys(h["command"] for g in groups for h in g["hooks"] if "args" not in h):
        plain = text[len(OPEN):].split(CLOSE)[0]
        ok = text.startswith(OPEN) and text.count(CLOSE) == 1 and text.endswith("\n<#\nPS\n#>") and "#>" not in plain; n += 1
        if not ok: bad += 1; print("FAIL form of the text:", event, text[:200])
        for shell in SHELLS:
            for root, conf in [(PLUGIN.as_posix(), ""), ("/nonexistent", "")] + ([(PLUGIN.as_posix(), "work"), ("/nonexistent", "work")] if ONLY_SET in text else []):
                seen = []
                for c in (plain, text):
                    with tempfile.TemporaryDirectory() as d:
                        h = Path(d).resolve().as_posix()
                        env = {**{k: os.environ[k] for k in ("PATH", "TEMP", "TMP", "SYSTEMROOT", "LANG") if k in os.environ}, "HOME": h, "USERPROFILE": h, "CLAUDE_PLUGIN_ROOT": root, "SELF_IMPROVE_TODAY": "2026-12-08", **({"CLAUDE_CONFIG_DIR": h + "/" + conf} if conf else {})}
                        hook = json.dumps({"session_id": "s", "cwd": h, "prompt": "we always use pnpm", "tool_name": "Write", "tool_input": {"file_path": h + f"/{conf or '.claude'}/rules/x.md", "content": SECRET}})
                        q = subprocess.run(shell + [c], input=hook.encode(), capture_output=True, env=env, cwd=d)
                        seen.append((q.returncode, q.stdout.replace(h.encode(), b"~"), re.sub(rb"line \d+", b"line", q.stderr.replace(h.encode(), b"~"))))
                n += 1
                if seen[0] != seen[1] or (event == "PreToolUse" and root != "/nonexistent" and (b'"deny"' in seen[1][1]) != (bool(conf) or ONLY_SET not in text)) or (ONLY_SET in text and not conf and seen[1] != (0, b"", b"")): bad += 1; print("FAIL", event, shell[0], root, conf, seen)
print(f"{n - bad}/{n} passed, in {', '.join(s[0] for s in SHELLS)}")
sys.exit(bad > 0)
