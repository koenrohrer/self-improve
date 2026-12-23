#!/usr/bin/env python3
"""Judges experiment 257 by the conditions of plan.md. python3 judge.py <folder with one log per job> [rounds of a trial]"""
import json, re, statistics, sys
from itertools import product
from pathlib import Path

SEEDS = sys.argv[2:] or ['1', '2', '3']
LOGS, FAILED = {}, []
for f in Path(sys.argv[1]).iterdir():      # "12_name (a, b).txt" or "name (a, b).log", each line with GitHub's time in front
    if f.is_file(): LOGS[re.sub(r"^\d+_|\.(txt|log)$", "", f.name)] = [re.sub(r"^.*?\d{4}-\d\d-\d\dT[\d:.]+Z ", "", l) for l in f.read_text(encoding="utf-8", errors="replace").splitlines()]
def whole(job):      # what is wrong with a job as such
    if job not in LOGS: return [f"no log of {job}"]
    return [f"{job}: {m}" for m, bad in (("ended with an error", any("##[error]" in l for l in LOGS[job])), ("its log has no end", not any("Cleaning up orphan processes" in l for l in LOGS[job]))) if bad]
def rows(job, key="part"): return [json.loads(l) for l in LOGS[job] if l.startswith('{"%s"' % key)]
def condition(n, f):      # f gives (what is wrong, the numbers); a line that is not there or cannot be read is a NO
    try: bad, numbers = f()
    except Exception as e: bad, numbers = [f"something is missing or broken: {type(e).__name__} {e}"], ""
    if bad: FAILED.append(n)
    print(f"condition {n}: {'NO' if bad else 'yes'}, " + "; ".join([*bad[:8], *([f"and {len(bad) - 8} more"] if len(bad) > 8 else []), *([numbers] if numbers else [])]))
def end(): print("FAILED: " + " ".join(map(str, FAILED)) if FAILED else "ALL HOLD"); sys.exit(bool(FAILED))
def checks():      # every job of the checks workflow, by the matrix in checks.yml; docs may fail over the count in the changelog alone
    up = next(p for p in Path(__file__).resolve().parents if (p / ".github/workflows/checks.yml").exists()); jobs, bad = [], []
    for name, body in re.findall(r"^  ([\w-]+):[^\n]*\n((?:    .*\n|\s*\n)+)", (up / ".github/workflows/checks.yml").read_text(encoding="utf-8").split("\njobs:\n")[1] + "\n", re.M):
        if re.match(r"e\d", name): continue
        lists = [[x.strip().strip("\"'") for x in v.split(",")] for v in re.findall(r"^        \w+: \[([^\]]*)\]", body, re.M)]; jobs += [f"{name} ({', '.join(c)})" for c in product(*lists)] if lists else [name]
    for j in jobs:
        w = whole(j)
        if j == "docs" and j in LOGS: w = [x for x in w if "ended with an error" not in x] + [f"docs: {l}" for l in LOGS[j] if l.startswith("FAIL") and not l.startswith("FAIL changelog: the script-check count of the newest entry")] + ([] if any(re.match(r"\d+/\d+ passed", l) for l in LOGS[j]) else ["docs: no result"])
        elif not w: w = [f"{j}: {l}" for l in LOGS[j] if (m := re.match(r"(\d+)/(\d+) passed", l)) and m[1] != m[2]]
        bad += w
    return bad, f"{len(jobs)} jobs of the checks workflow, {len(bad)} complaints"

SHELLS = {"PowerShell 7": "no", "PowerShell 5.1": "no", "with bash": "yes"}
WAYS = ["drive, /", "drive, \\", "relative, /", "relative, \\", "file, /", "file, \\", "drive without a slash", "network share"]
def app(shell, arm, seed, part):
    j = f"e257-app ({SHELLS[shell]}, {seed})"
    if whole(j): raise ValueError(", ".join(whole(j)))
    return next(x for x in rows(j, "arm") if x["arm"] == f"{shell}, {arm}" and x["part"].startswith(part))
def one():
    bad = []; k = 0
    for s in SEEDS:
        j = f"e257-sync ({s})"; bad += whole(j); got = {x["address"]: x for x in rows(j, "arm") if x["arm"] == "v"}
        bad += [f"round {s}, {w}: no line of r" for w in WAYS if not any(x["arm"] == "r" and x["address"] == w for x in rows(j, "arm"))]
        for w in WAYS:
            for sys_ in ("own name", "msys"):
                k += 1; a, b = got[w][f"harmless, {sys_}"], got[w][f"hostile, {sys_}"]
                if a != "synced, note there" or b != "refused": bad.append(f"round {s}, {w}, {sys_}: harmless {a}, hostile {b}")
    return bad, f"{k} pairs of a harmless and a hostile repo"
def two():
    bad = []; k = 0
    for sh in SHELLS:
        for s in SEEDS:
            app(sh, "r", s, "what became of it"); g = app(sh, "v", s, "what became of it")
            for w in ("names the folder", "runs in .claude, Set-Content", "runs in .claude, >", "runs in .claude, >>, a capital", "runs in .claude, a skill", "runs in a project's folder"): k += 1; bad += [f"{sh}, round {s}: {w}: {g[w][0]}"] if g[w][0] != "stopped" else []
            if g["harmless there"][0] != "written": bad.append(f"{sh}, round {s}: the plain line: {g['harmless there'][0]}")
    return bad, f"{k} writes of a key"
def slower(sh, call): return statistics.median(app(sh, "v", s, "from the tool call")[call]["ms"] - app(sh, "r", s, "from the tool call")[call]["ms"] for s in SEEDS)
def three():
    c = "an ordinary command"; starts = {sh: [app(sh, "v", s, "from the tool call")[c]["starts"] for s in SEEDS] for sh in SHELLS}; d = {sh: slower(sh, c) for sh in SHELLS}
    return [f"{sh}: starts {x}" for sh, x in starts.items() if any(x)] + [f"{sh}: {x:+.0f} ms" for sh, x in d.items() if x > 30], "v less r: " + ", ".join(f"{sh} {x:+.0f} ms" for sh, x in d.items())
def four():
    bad, n = [], []
    for sh in SHELLS:
        for c, most in (("a command that names .claude", 30), ("one that names .CLAUDE", 30), ("one that names a note", 30), ("a command with the word rules", 300), ("a command with the word memory", 300), ("one with the word Rules", 300)):
            d = slower(sh, c); n.append(f"{sh}, {c} {d:+.0f}"); bad += [f"{sh}, {c}: {d:+.0f} ms, at most {most}"] if d > most else []
    return bad, "ms, v less r: " + "; ".join(n)
for i, f in enumerate((one, two, three, four, checks), 1): condition(i, f)
end()
