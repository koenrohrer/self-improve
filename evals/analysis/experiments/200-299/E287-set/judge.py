"""Experiment 287: python3 -I judge.py <folder>, with the log of every job of the run in it as <job name>.txt, and jobs.json (gh run view RUN --json jobs). A missing, broken or additional line is a NO. SEEDS="1 2 3" for a trial."""
import json, os, re, sys
from pathlib import Path
SEEDS = os.environ.get("SEEDS", "8841 8842 8843").split(); BASH = ["ubuntu-26.04", "macos-15", "windows-2025"]; failed = []; broken = []; X = []
D = Path(sys.argv[1]); LOGS = {f.stem: f.read_text(encoding="utf-8", errors="replace") for f in D.glob("*.txt")}
CHANGED = ["hooks/win/apps/copilot.ps1", "hooks/win/copilot.ps1", "hooks/win/secret-guard.ps1", "hooks/win/si.ps1"]; CALLS = ["Copilot start", "Copilot guard, another file", "Copilot guard, a note", "Claude Code session start", "Claude Code request", "Claude Code guard, a note"]
for part, os_ in [("ps", "windows-2025")] + [("bash", o) for o in BASH]:
    want = [("files", None, None)] + ([(p, s, c) for s in ("5.1", "7") for p, c in [("the same", None)] + [("time", c) for c in CALLS]] if part == "ps" else [("the same", "bash", None)])
    for s in SEEDS:
        name = f"e287 ({part}, {os_}, {s})"; l = []
        for q in LOGS.get(name, "").splitlines():
            if '{"part"' in q:
                try: l.append(json.loads(q[q.index('{"part"'):]))
                except ValueError: broken.append(f"{name}: a broken line")
        if [(d["part"], d.get("shell"), d.get("what")) for d in l] != want or any(str(d["seed"]) != s or d["on"] != part for d in l): broken.append(f"{name}: {len(l)} lines, not the {len(want)} it should have")
        X += [(name, d) for d in l]
part = lambda p: [(w, d) for w, d in X if d["part"] == p]
def say(n, text, wrong, all_=True):
    wrong = (broken if all_ else []) + wrong; failed.extend([n] if wrong else []); print(f"condition {n}: {'NO' if wrong else 'yes'}, {text}" + (f"; {len(wrong)} wrong: " + " | ".join(wrong[:5]) if wrong else ""))
KEYS = ("same exit", "same output", "error text in both or none", "same files"); S = part("the same"); total = lambda k: sum(d[k] for _, d in S)
say(1, f"{total('events')} events, the same: " + ", ".join(f"{k} {total(k)}" for k in KEYS) + f"; asked again for lack of time {total('asked again, no time')}", [f"{w} {d['shell']}: {d['first_differences'][:2]}" for w, d in S if any(d[k] != d["events"] for k in KEYS)])
def least(w, d):      # what each run has to hold at least
    if d["on"] == "ps": return {"events": 500, "first sessions": 1, "Copilot start: with notes": 20, **{f"{a}: {b}": 20 for a in ("Claude Code PreToolUse", "Copilot guard") for b in ("refused", "let through")}}
    return {"events": 500, "first sessions": 1} | ({} if "windows" in w else {"Codex start: with notes": 8, "Copilot start: with notes": 8})
short = [f"{w} {d['shell']}: {k} {got} of {n}" for w, d in S for k, n in least(w, d).items() for got in [d[k] if k in d else d["kinds"].get(k, 0)] if got < n]
say(2, "enough of each; the fewest: " + ", ".join(f"{k} {min(d['kinds'].get(k, 0) for _, d in S if d['on'] == 'ps')}" for k in ("Copilot start: with notes", "Claude Code PreToolUse: refused", "Copilot guard: refused")) if S else "nothing", short)
say(3, f"the files that differ: {', '.join(sorted({f for _, d in part('files') for f in d['differ']}))}", [w for w, d in part("files") if d["differ"] != CHANGED])
T = [(f"{w} {d['shell']}, {d['what']}", d["v less r, ms"], d["pairs"]) for w, d in part("time")]
say(4, "v less r, at most: " + ", ".join(f"{c} {max([m for w, m, _ in T if w.endswith(', ' + c)] or [0])} ms" for c in CALLS), [f"{w}: {m} ms, {n} pairs" for w, m, n in T if m > 30 or n != 21])
def passed(name): return bool(re.search(r"(?<!\d)([1-9]\d*)/\1 passed", LOGS.get(name, ""))) and not re.search(r"(?m)(^|Z )FAIL ", LOGS.get(name, ""))
C = ["copilot-windows (hooks 5.1)", "copilot-windows (hooks 7)", *[f"scripts ({o}, test_si)" for o in ("ubuntu-26.04", "ubuntu-24.04", "macos-15")], "windows (check)"]
say(5, "the checks of the definition: " + ", ".join(C), [c for c in C if not passed(c)], False)
try: jobs = {j["name"]: j["conclusion"] for j in json.loads((D / "jobs.json").read_text(encoding="utf-8"))["jobs"]}
except (OSError, ValueError, KeyError): jobs = {}
docs = re.findall(r"(?m)(?:^|Z )FAIL (.*)", LOGS.get("docs", "")); fine = jobs.get("docs") == "success" or docs and all(x.startswith("changelog:") for x in docs)
say(6, f"{sum(c == 'success' for c in jobs.values())} of {len(jobs)} jobs green, docs: {jobs.get('docs')}" + (f" ({'; '.join(docs)[:200]})" if docs else ""), [f"{n}: {c}" for n, c in jobs.items() if c != "success" and n != "docs"] + ([] if fine else ["docs"]) + [f"{c} is missing" for c in C if c not in jobs], False)
print("FAILED: " + ", ".join(map(str, failed)) if failed else "ALL HOLD")
