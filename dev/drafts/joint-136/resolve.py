"""The conflicts known between experiment 292 (side/win-speed) and the others: three places in win/si.ps1, with 287 and 289, and the list in docs/limits.md, with 290 and 291; and the made-up lines of 290 and 293 in dev/test_secret_guard.py. Run it in the top folder of a worktree with such a merge open: python3 -I resolve.py
A conflict that is not one of these stays as it is and is shown. Nothing is staged or committed."""
import re, subprocess, sys
from pathlib import Path
left = []; done = []; OLD = [x for c in ("2f6c770c", "3ea2435e", "55ec4c68") for x in subprocess.run(["git", "show", f"{c}:docs/limits.md"], capture_output=True, check=True).stdout.decode("utf-8").splitlines(True)]      # 0.2.135, and 290's first wording, which 293 still carries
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
    if F.name == "test_secret_guard.py":      # the made-up lines of 290 and of 293 stand next to each other: all of them, each once
        done.append("test lines"); return a + "".join(x for x in b.splitlines(True) if x not in a.splitlines(True))
    if F.name == "limits.md":      # limits.md: of a point that one side changed, the changed one; the points new in one side behind it
        l, k = a.splitlines(True), b.splitlines(True); name = lambda x: x[:45]; mine, theirs = {name(x): x for x in l}, {name(x): x for x in k}
        if not [n for n in mine.keys() & theirs.keys() if mine[n] != theirs[n] and mine[n] not in OLD and theirs[n] not in OLD]:      # none changed on both sides
            out = [theirs[name(x)] if x in OLD and name(x) in theirs else x for x in l]; at = next((i + 1 for i, x in enumerate(out) if x.startswith("- The secret guard looks")), len(out)); out[at:at] = [x for x in k if name(x) not in mine]; done.append("limits"); return "".join(out)
    left.append(m[0]); return m[0]
for F in map(Path, ("plugin/hooks/win/si.ps1", "docs/limits.md", "dev/test_secret_guard.py")):
    old = F.read_bytes(); t = re.sub(r"(?ms)^<<<<<<< [^\n]*\n(.*?)^=======\n(.*?)^>>>>>>> [^\n]*\n", pick, old.decode("utf-8")).encode("utf-8")
    if t != old: F.write_bytes(t)
print(f"solved: {', '.join(done) or 'none'}"); print("".join("STILL OPEN:\n" + x for x in left), end=""); sys.exit(bool(left))
