import sys; V = sys.argv[1]; sys.argv = ["x", "--powershell", V]
from pathlib import Path
src = Path("dev/test_config_dir.py").read_text(encoding="utf-8").split("FORMS = ")[0]; __file__ = str(Path("dev/test_config_dir.py").resolve()); exec(src)
b = Box("", ".claude"); f = b.put(b.c / "rules/gateway.md", HEAD + LINE); b.put(b.c / "self-improve/settings.md", "mode: ask\n"); b.talk("Hello, what is the time?", "Noon.", "No, keep all my notes as they are.")
for d in b.p, b.c:
    for c in ("rm '%s'" % f.as_posix(), 'rm "$env:USERPROFILE/.claude/rules/gateway.md"', "rm rules/gateway.md", "rm ./rules/gateway.md", "Set-Content rules/gateway.md x"): print("default folder, from", d.name, "|", c, "|", "refused" if "deny" in b.call("PowerShell", cwd=d, command=c) else "NOT refused")
