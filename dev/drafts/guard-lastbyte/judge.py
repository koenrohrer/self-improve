#!/usr/bin/env python3
"""Judges experiment 256 by the conditions of plan.md. python3 judge.py <folder with one log per job> [seeds of a trial]"""
import json, re, statistics, sys
from itertools import product
from pathlib import Path

SEEDS = sys.argv[2:] or ['9111', '9112', '9113']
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

CHECKS = ["a password with '\\xe0' in it, sent as it is",
          "a password with '\\u05e0' in it, sent as it is",
          "a password with '\\u4e20' in it, sent as it is",
          "a password with '\\u4800' in it, sent as it is",
          "a password with '\\U0001f620' in it, sent as it is",
          "a sentence with a letter in the password, sent as it is",
          "a letter in a password inside a URL, sent as it is",
          "a password in the memory of a project whose folder has such a letter",
          "scan reads a password with a letter that holds the byte A0 to its end",
          "a script in a folder with such a letter is looked through before it is run",
          "what stands behind VAR=value, or is the rest of a name, is no argument",
          "a skill's own script that was run from such a folder counts as run",
          "a copy inside of such a folder does not reach out, one to another folder does",
          "a command behind VAR=value in a step's text is found whole",
          "worked: the program behind VAR=value is found when the value has such a letter"]
OSES = ["windows-2025", "ubuntu-26.04", "macos-15"]; RUNS = {}
def every():
    for o in OSES:
        for s in SEEDS:
            j = f"e256 ({o}, {s})"
            if whole(j): raise ValueError(", ".join(whole(j)))
            RUNS[o, s] = rows(j)
            for t in ("none", "C.UTF-8"):
                p = {x["part"]: x for x in RUNS[o, s] if x.get("language") == t}; gone = [f"{k}, {a}" for k in ("guard", "helpers") for a in "rv" if f"{k}, {a}" not in p]
                if gone: raise ValueError(f"{j}, {t}: no line for {', '.join(gone)}")
                yield f"{o}, {s}, {t}", p
def times(runs, long):      # v less r, the median of the seeds, for each call and system
    bad, most = [], {}
    for o in OSES:
        t = [next(x for x in runs[o, s] if x["part"] == "ms of ordinary calls") for s in SEEDS]
        for c in t[0]:
            if c == "part": continue
            d = statistics.median(x[c]["v less r"] for x in t); p = 100 * statistics.median(x[c]["v less r"] / x[c]["r"] for x in t); k = (o, "long" if long in c else "short")
            if (p > 10 if long in c else d > (5 if o == "windows-2025" else 1)): bad.append(f"{o}, {c}: {d:+.2f} ms, {p:+.1f}%")
            if any(x[c]["pairs"] < (101 if long in c else 301) for x in t): bad.append(f"{o}, {c}: too few pairs")
            most[k] = max(most.get(k, -999), p if long in c else d)
    return bad, "most, v less r: " + ", ".join(f"{o} {v:+.1f}% ({k})" if k == "long" else f"{o} {v:+.2f} ms ({k})" for (o, k), v in most.items())
def new_checks():      # the new checks fail with r on Windows, and nothing fails with v on any system
    bad = []; J = "e256-checks (%s, %s)"; r = J % ("windows-2025", "r"); bad += whole(r)
    bad += [f"r passes: {n}" for n in CHECKS if not any(l.startswith("FAIL " + n) for l in LOGS[r])]; other = [l for l in LOGS[r] if l.startswith("FAIL") and not any(l.startswith("FAIL " + n) for n in CHECKS)]
    for j in [r] + [J % (o, "v") for o in OSES]:
        n = [m for m in (re.match(r"(\d+)/(\d+) passed", l) for l in LOGS[j]) if m]
        if len(n) != 3 or j != r and any(m[1] != m[2] for m in n): bad.append(f"{j}: {[m[0] for m in n]}")
        if j != r: bad += whole(j) + [f"{j}: {l[:120]}" for l in LOGS[j] if l.startswith("FAIL")]
    b, numbers = checks(); return bad + b, f"with r {len(CHECKS)} new checks looked for, {len(other)} others fail; {numbers}"
def one():
    bad, a, r0 = [], [], []
    for n, p in every():
        r, v = p["guard, r"], p["guard, v"]; a.append(v["stopped with A0"]); r0.append(r["stopped with A0"]) if n.startswith("windows") and n.endswith("none") else None
        if v["secrets"] != 78 or v["stopped with A0"] != v["stopped with A1"] or v["missed with A0 alone"] or v["stopped with A1"] < r["stopped with A1"]: bad.append(f"{n}: v stopped {v['stopped with A0']} with A0 and {v['stopped with A1']} with A1, r {r['stopped with A1']}")
    return bad, f"v stopped {min(a)} to {max(a)} of 78 with A0, as many as with A1; r on Windows with no language {min(r0)} to {max(r0)}"
def two():
    bad = []; lines = h = 0
    for n, p in every(): h += p["guard, v"]["harmless"]; bad += [f"{n}: {x}" for x in p["guard, v"]["refused by v, not by r"]]
    for (o, s), x in RUNS.items():
        t = [y for y in x if y["part"] == "real text"]; lines += sum(y["lines with the byte"] for y in t); bad += [f"{o}, {s}, {y['file']}: {len(y['by v only'])} lines by v only" for y in t if y["by v only"]] + ([] if len(t) == 11 else [f"{o}, {s}: {len(t)} files of real text, not 11"])
    return bad, f"{h} harmless calls, {lines} lines of real text"
def three():
    bad = []; k = 0
    for n, p in every():
        v = p["helpers, v"]; k += v["cases"]; bad += [f"{n}: {x}" for x in v["other answer with A0"] if x.startswith(("sessions", "try"))] + [f"{n}: another answer than r: {x}" for x in v["another answer than r with A1"]] + ([] if v["cases"] == 18 else [f"{n}: {v['cases']} cases"])
    return bad, f"{k} cases"
def four(): list(every()); return times(RUNS, "30 KB")
for i, f in enumerate((one, two, three, four, new_checks), 1): condition(i, f)
end()
