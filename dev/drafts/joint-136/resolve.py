"""The conflicts known between experiment 292 (side/win-speed) and the others: three places in win/si.ps1, with 287 and 289, and the list in docs/limits.md, with 290 and 291. Run it in the top folder of a worktree with such a merge open: python3 -I resolve.py
A conflict that is not one of these stays as it is and is shown. Nothing is staged or committed."""
import re, sys
from pathlib import Path
left = []; done = []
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
    if both.count("- The secret guard looks for known key formats") == 2:      # limits.md: both sides added points around this one, which has to be the same on both
        l, k = a.splitlines(True), b.splitlines(True); same = "- The secret guard looks for known key formats"
        if [x for x in l if x.startswith(same)] == [x for x in k if x.startswith(same)]: done.append("limits"); return "".join(l + [x for x in k if x not in l])
    left.append(m[0]); return m[0]
for F in map(Path, ("plugin/hooks/win/si.ps1", "docs/limits.md")):
    old = F.read_bytes(); t = re.sub(r"(?ms)^<<<<<<< [^\n]*\n(.*?)^=======\n(.*?)^>>>>>>> [^\n]*\n", pick, old.decode("utf-8")).encode("utf-8")
    if t != old: F.write_bytes(t)
print(f"solved: {', '.join(done) or 'none'}"); print("".join("STILL OPEN:\n" + x for x in left), end=""); sys.exit(bool(left))
