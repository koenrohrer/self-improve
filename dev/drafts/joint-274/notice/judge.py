"""Messages that Claude Code or another session sends are no requests: python3 judge.py <folder of job logs>. Reads the script checks with the new version, and the control with the two scripts from before. Anything missing is a NO."""
import re, sys
from pathlib import Path
LOGS = {re.sub(r"^-?\d+_|\.(txt|log)$", "", f.name): f.read_text(encoding="utf-8", errors="replace") for f in Path(sys.argv[1]).iterdir() if f.is_file()}; failed = []
NEW = "a message Claude Code or another session sent is no request and no answer"; OLD = ["plugin/hooks/lib/prompt.sh", "plugin/hooks/win/si.ps1"]
def read(job):
    """-> (passed, of, the checks that failed). The times GitHub puts in front are cut off."""
    t = [re.sub(r"^\ufeff?\S+Z ", "", l) for l in LOGS.get(job, "").splitlines()]; n = [m.groups() for l in t for m in [re.match(r"(\d+)/(\d+) passed", l)] if m]; assert len(n) == 1, f"{job}: {len(n)} totals"
    return int(n[0][0]), int(n[0][1]), sorted(l[5:].split(" | ")[0].strip() for l in t if l.startswith("FAIL ")), [l[12:].strip() for l in t if l.startswith("CONTROL old ")]
def condition(n, f):
    try: said, wrong = f()
    except Exception as e: said, wrong = "", [f"{type(e).__name__}: {e}"]
    if wrong: failed.append(n)
    print(f"condition {n}: {'NO' if wrong else 'yes'}, {said}" + (f"; {len(wrong)} wrong: " + " | ".join(map(str, wrong[:4])) if wrong else ""))
WITH = {"scripts (ubuntu-26.04, test_si)": "ubuntu-26.04", "scripts (macos-15, test_si)": "macos-15", "windows-without-git-bash (alone)": "windows-2025"}
def new():
    x = {j: read(j) for j in WITH}; return "with the new version " + ", ".join(f"{a} of {b} in {j}" for j, (a, b, *_) in x.items()), [f"{j}: {f or 'not all passed'}" for j, (a, b, f, _) in x.items() if a != b or f or not a]
def control(systems, want):
    x = {o: read(f"eNNN-control ({o})") for o in systems}; full = {o: read(j)[1] for j, o in WITH.items()}
    return "with the old scripts failed: " + ", ".join(f"{len(f)} on {o}" for o, (_, _, f, _) in x.items()), [f"{o}: {f}, {b - a} of {b}, of {full[o]} with the new version, replaced {old}" for o, (a, b, f, old) in x.items() if f != want or b - a != len(want) or b != full[o] or old != OLD]
condition(1, new); condition(2, lambda: control(["ubuntu-26.04", "macos-15"], ["prompt: " + NEW])); condition(3, lambda: control(["windows-2025"], [f"PowerShell {v}: {NEW}" for v in ("5.1", "7")]))
print("condition 4, the jobs of the checks: judged for the whole run, see the plan"); print("FAILED: " + ", ".join(map(str, failed)) if failed else "ALL HOLD")
