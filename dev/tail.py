import json, os, subprocess, sys, tempfile, shutil
from pathlib import Path
B = r"C:\Program Files\Git\bin\bash.exe" if os.name == "nt" else "/bin/bash"; root = Path(sys.argv[1]).resolve()
def call(h, lang, *a, i=b""):
    e = {k: v for k, v in os.environ.items() if k not in ("LANG", "LC_ALL", "LC_CTYPE")}; e.update(HOME=str(h), USERPROFILE=str(h), CLAUDE_PLUGIN_ROOT=str(root), SELF_IMPROVE_TODAY="2026-12-08"); e.update({"LC_ALL": lang} if lang else {})
    return subprocess.run([B, (root / "hooks/si.sh").as_posix(), *a], input=i, capture_output=True, cwd=h, env=e).stdout
for lang in ("", "C", "C.UTF-8", "en_US.UTF-8"):
    for w in ("voil\u00e0", "\u05e0", "\u00c5", "caf\u00e9", "\u2026", "\u4e60", "\u00e0 la carte"):
        h = Path(tempfile.mkdtemp()); (h / ".claude/rules").mkdir(parents=True); call(h, lang, "note", "tool", "--ok", i=("keep " + w + "\n").encode())
        f = h / ".claude/rules/tool.md"; b = f.read_bytes() if f.exists() else b""; good = ("keep " + w + " (2026-12, told by user)").encode() in b
        if not good: print("BROKEN", repr(lang), ascii(w), [l for l in b.split(b"\n") if l.startswith(b"- ")])
        shutil.rmtree(h, ignore_errors=True)
print("done", sys.platform)
