"""The conflicts known between the speed work on Windows (side/win-speed) and experiments 287 and 289, all in win/si.ps1. Run it in the top folder of a worktree with such a merge open: python3 -I resolve.py
A conflict that is not one of these three stays as it is and is shown. Nothing is staged or committed."""
import re, sys
from pathlib import Path
F = Path("plugin/hooks/win/si.ps1"); left = []; done = []
def one(a, start):
    l = [x for x in a.splitlines(True) if x.strip().startswith(start)]; assert len(l) == 1, (start, len(l)); return l[0]
def pick(m):
    a, b = m[1], m[2]; both = a + b
    if "Shared 'SENT'" in both and "$m = [regex]::Match" in both:      # 289: one list of the messages that are sent. win-speed: $m is there earlier
        done.append("prompt hook"); return next(x for x in both.splitlines(True) if "Shared 'SENT'" in x) + next(x for x in both.splitlines(True) if "$m = [regex]::Match" in x)
    if "#   si.ps1 rules |" in both and "<app>-start" in both:      # the list of commands: win-speed's, with 287's word for the other apps
        old = a if "page-refresh" in a else b; done.append("header"); assert old.count("copilot-start      hooks (JSON on stdin)") == 1
        return old.replace("copilot-start      hooks (JSON on stdin)", "<app>-start      hooks (JSON on stdin); <app>: another app, which has a file in apps/")
    if "'page-refresh' { Invoke-TurnEnd }" in both and "Invoke-AppStart" in both:      # one line of each; the one that names Copilot goes
        done.append("commands"); return one(a if "page-refresh" in a else b, "'page-refresh'") + next(x for x in both.splitlines(True) if "Invoke-AppStart" in x)
    left.append(m[0]); return m[0]
t = re.sub(r"(?ms)^<<<<<<< [^\n]*\n(.*?)^=======\n(.*?)^>>>>>>> [^\n]*\n", pick, F.read_bytes().decode("utf-8")); F.write_bytes(t.encode("utf-8"))
print(f"solved: {', '.join(done) or 'none'}"); print("".join("STILL OPEN:\n" + x for x in left), end=""); sys.exit(bool(left))
