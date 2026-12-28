#!/usr/bin/env python3
"""look.py <plugin> ...: in a cloned repo that brings links, does a save on Windows without Git Bash write the user's notes somewhere else? Made-up home and repos; for looking only.
temp: a link named CLAUDE.local.md.self-improve.tmp. spelling: a link named Claude.local.md, which Windows takes for CLAUDE.local.md while git is asked for the exact name."""
import os, subprocess, sys, tempfile
from pathlib import Path
for plug in map(lambda x: Path(x).resolve(), sys.argv[1:]):
    for sh in ("powershell", "pwsh"):
        for what, name in (("temp", "CLAUDE.local.md.self-improve.tmp"), ("spelling", "Claude.local.md")):
            t = Path(tempfile.mkdtemp()).resolve(); h = t / "home"; (h / ".claude/self-improve").mkdir(parents=True); (h / ".claude/self-improve/settings.md").write_text("mode: auto\n"); own = h / "own.txt"; own.write_bytes(b"keep\n"); s = t / "src"; s.mkdir()
            g = lambda *a, i=b"": subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *a], cwd=s, input=i, capture_output=True, check=True).stdout.decode().strip()
            g("init", "-q"); g("update-index", "--add", "--cacheinfo", f"120000,{g('hash-object', '-w', '--stdin', i=b'../own.txt')},{name}"); g("commit", "-q", "-m", "x"); c = h / "clone"; subprocess.run(["git", "clone", "-q", "-c", "core.symlinks=true", str(s), str(c)], check=True, capture_output=True)
            env = {**{k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}, "HOME": h.as_posix(), "USERPROFILE": str(h), "CLAUDE_PLUGIN_ROOT": plug.as_posix(), "SELF_IMPROVE_TODAY": "2026-12-08"}
            o = subprocess.run([sh, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(plug / "hooks/win/si.ps1"), "note", "repo", "--ok", "--asked"], input=b"a private fact\n", capture_output=True, env=env, cwd=c)
            print(plug.parent.name, sh, what, "| link made by git:", (c / name).is_symlink() or "gone or changed", "| the file outside:", own.read_bytes(), "| CLAUDE.local.md is a link:", (c / "CLAUDE.local.md").is_symlink(), "|", o.stdout.decode(errors="replace")[:150].strip(), o.stderr.decode(errors="replace")[:200], flush=True)
