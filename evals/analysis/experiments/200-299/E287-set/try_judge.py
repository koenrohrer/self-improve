"""The judge of experiment 287 on made-up logs: a run in which all is well, and the same with one thing wrong. python3 try_judge.py"""
import json, os, subprocess, sys, tempfile
from pathlib import Path
J = Path(__file__).with_name("judge.py"); CALLS = ["Copilot start", "Copilot guard, another file", "Copilot guard, a note", "Claude Code session start", "Claude Code request", "Claude Code guard, a note"]
CHANGED = ["hooks/win/apps/copilot.ps1", "hooks/win/copilot.ps1", "hooks/win/secret-guard.ps1", "hooks/win/si.ps1"]; CHECKS = ["copilot-windows (hooks 5.1)", "copilot-windows (hooks 7)", "scripts (ubuntu-26.04, test_si)", "scripts (ubuntu-24.04, test_si)", "scripts (macos-15, test_si)", "windows (check)"]
PS, MAC = "e287 (ps, windows-2025, 2)", "e287 (bash, macos-15, 3)"
def good():
    L = {}
    for part, o in (("ps", "windows-2025"), ("bash", "ubuntu-26.04"), ("bash", "macos-15"), ("bash", "windows-2025")):
        for s in (1, 2, 3):
            b = {"seed": s, "on": part}; same = lambda sh: {"part": "the same", **b, "shell": sh, "events": 600, "same exit": 600, "same output": 600, "error text in both or none": 600, "same files": 600, "first sessions": 2, "asked again, no time": 0, "first_differences": [],
                "kinds": {"Copilot start: with notes": 20, "Codex start: with notes": 8, "Claude Code PreToolUse: refused": 20, "Claude Code PreToolUse: let through": 20, "Copilot guard: refused": 20, "Copilot guard: let through": 20} if not (part == "bash" and "windows" in o) else {}}
            L[f"e287 ({part}, {o}, {s})"] = [{"part": "files", **b, "differ": CHANGED}] + ([x for sh in ("5.1", "7") for x in [same(sh)] + [{"part": "time", **b, "shell": sh, "what": c, "pairs": 21, "r, ms": 500, "v less r, ms": 30} for c in CALLS]] if part == "ps" else [same("bash")])
    return L, {c: "384/384 passed" for c in CHECKS} | {"docs": "FAIL changelog: the script-check count\n25/26 passed"}, {**{n: "success" for n in [*L, *CHECKS, "page"]}, "docs": "failure"}
def judge(change):
    L, T, jobs = good(); change(L, T, jobs)
    with tempfile.TemporaryDirectory() as d:
        for n, l in L.items(): (Path(d) / f"{n}.txt").write_text("2026-12-24T23:00:00.1Z start\n" + "".join("2026-12-24T23:00:00.1Z " + (x if isinstance(x, str) else json.dumps(x)) + "\n" for x in l))
        for n, t in T.items(): (Path(d) / f"{n}.txt").write_text("".join(f"2026-12-24T23:00:00.1Z {x}\n" for x in t.split("\n")))
        if jobs: (Path(d) / "jobs.json").write_text(json.dumps({"jobs": [{"name": n, "conclusion": c} for n, c in jobs.items()]}))
        return subprocess.run([sys.executable, "-I", str(J), d], capture_output=True, text=True, env={**os.environ, "SEEDS": "1 2 3"})
def at(n, i, k, v): return lambda L, T, jobs: L[n][i].__setitem__(k, v)
def few(n, i, k, v): return lambda L, T, jobs: L[n][i]["kinds"].__setitem__(k, v)
TRY = [("all is well", lambda *a: None, "ALL HOLD"), *[(k, at(PS, 1, k, 599), "FAILED: 1") for k in ("same exit", "same output", "error text in both or none", "same files")], ("one other answer in bash", at(MAC, 1, "same output", 599), "FAILED: 1"),
    ("few events", lambda L, T, j: L[PS][8].update({k: 499 for k in ("events", "same exit", "same output", "error text in both or none", "same files")}), "FAILED: 2"), ("no first session", at(MAC, 1, "first sessions", 0), "FAILED: 2"), ("few starts in Codex", few(MAC, 1, "Codex start: with notes", 7), "FAILED: 2"), ("few refused", few(PS, 8, "Copilot guard: refused", 19), "FAILED: 2"),
    ("one more file differs", at(MAC, 0, "differ", CHANGED + ["hooks/si.sh"]), "FAILED: 3"), ("nothing differs", at(PS, 0, "differ", []), "FAILED: 3"), ("slow", at(PS, 3, "v less r, ms", 30.1), "FAILED: 4"), ("few pairs", at(PS, 3, "pairs", 20), "FAILED: 4"),
    ("a check failed", lambda L, T, j: T.update({CHECKS[1]: "FAIL PowerShell 7: a fourth app\n383/384 passed"}), "FAILED: 5"), ("a check with no log", lambda L, T, j: T.pop(CHECKS[0]), "FAILED: 5"), ("no check ran", lambda L, T, j: T.update({CHECKS[0]: "0/0 passed"}), "FAILED: 5"),
    ("a job is red", lambda L, T, j: j.update(page="failure"), "FAILED: 6"), ("a job was cancelled", lambda L, T, j: j.update(page="cancelled"), "FAILED: 6"), ("docs fails over something else", lambda L, T, j: T.update(docs="FAIL readme: a link\n25/26 passed"), "FAILED: 6"), ("docs died", lambda L, T, j: T.update(docs="Traceback"), "FAILED: 6"), ("no list of jobs", lambda L, T, j: j.clear(), "FAILED: 6"),
    ("a job without lines", lambda L, T, j: L[MAC].clear(), "FAILED: 1, 2, 3, 4"), ("a line twice", lambda L, T, j: L[PS].append(L[PS][-1]), "FAILED: 1, 2, 3, 4"), ("a broken line", lambda L, T, j: L[PS].append('{"part": "ti'), "FAILED: 1, 2, 3, 4"), ("another seed", at(MAC, 1, "seed", 4), "FAILED: 1, 2, 3, 4")]
bad = 0
for name, change, want in TRY:
    q = judge(change); got = (q.stdout.strip().split("\n") or [""])[-1]
    if got != want or q.returncode or q.stderr: bad += 1; print(f"WRONG {name}: wanted {want}, got {got} {q.stderr[-300:]}")
print(f"{len(TRY) - bad}/{len(TRY)} as they should be"); sys.exit(bool(bad))
