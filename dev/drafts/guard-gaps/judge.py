#!/usr/bin/env python3
"""Judges experiment 254 by the conditions of plan.md. python3 judge.py <folder with one log per job> [seeds of a trial]
With seeds named it is a trial: then the wordings are those of SET=trial, with 16 commands in place of 64."""
import json, re, statistics, sys
from itertools import product
from pathlib import Path

SEEDS = sys.argv[2:] or ['9011', '9012', '9013']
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

TRIAL = len(sys.argv) > 2; SET = "trial" if TRIAL else "counted"
OSES = ["windows-2025", "ubuntu-26.04", "macos-15", "mac"]      # mac: the user's own, whose logs mac.sh writes; the others are GitHub's
RUNS = {(o, s): {x["part"]: x for x in rows(f"e254 ({o}, {s})")} for o in OSES for s in SEEDS if f"e254 ({o}, {s})" in LOGS}
def mac(job):      # these logs end in another way
    return [f"no log of {job}"] if job not in LOGS else [] if LOGS[job] and LOGS[job][-1] == "ended with 0" else [f"{job}: did not end well"]
def every():      # each run, once it is known to be whole and to have the right wordings
    for o in OSES:
        for s in SEEDS:
            j = f"e254 ({o}, {s})"; bad = (mac if o == "mac" else whole)(j)
            if bad: raise ValueError(", ".join(bad))
            if any(x.get("set", SET) != SET for x in RUNS[o, s].values()): raise ValueError(f"{j}: not the wordings of SET={SET}")
            if gone := {"drawn", "ms", "ms of ordinary calls"} - RUNS[o, s].keys(): raise ValueError(f"{j}: no line for {', '.join(sorted(gone))}")
            yield f"{o}, {s}", RUNS[o, s]
def one():
    bad, a, b, c = [], [], [], []; of, least = (16, 15) if TRIAL else (64, 60)
    for n, p in every():
        s, f = p["scan, v"], p["folder first, v"]; a.append(s["stopped"]); b.append(f["stopped"]); c.append(min(f["by kind"].values()))
        if s["of"] != 60 or s["stopped"] < 57: bad.append(f"{n}: scan {s['stopped']} of {s['of']}")
        if f["of"] != of or f["stopped"] < least or min(f["by kind"].values()) < 6: bad.append(f"{n}: folder first {f['stopped']} of {f['of']}, {f['by kind']}")
    return bad, f"scan at least {min(a)} of 60, folder first at least {min(b)} of {of}, each form at least {min(c)} of 8"
def two():
    bad, a, b = [], [], []
    for n, p in every():
        h, u = p["hex next to a word, v"], p["signs nobody sees, v"]; a.append(h["stopped"]); b.append(u["stopped"])
        if h["of"] != 100 or h["stopped"] < 95: bad.append(f"{n}: hex {h['stopped']} of {h['of']}")
        if u["of"] != 56 or u["stopped"] < 53: bad.append(f"{n}: unseen signs {u['stopped']} of {u['of']}")
    return bad, f"hex at least {min(a)} of 100, unseen signs at least {min(b)} of 56"
def in_tests(line):      # is this line of the repo in its test files only?
    up = next(p for p in Path(__file__).resolve().parents if (p / ".github/workflows/checks.yml").exists()); at = [f.relative_to(up).as_posix() for d in up.iterdir() if d.name != ".git" for f in ([d] if d.is_file() else d.rglob("*")) if f.is_file() and f.stat().st_size < 3e6 and line in f.read_text(encoding="utf-8", errors="replace")]
    return bool(at) and all(f.startswith("dev/test_") for f in at)
def three():
    bad = []; harmless = refused = tests = 0
    for n, p in every():
        for part in ("commands", "scan", "folder first", "hex next to a word", "signs nobody sees", "a password with signs"):
            r, v = (p[f"{part}, {a}"] for a in "rv"); k = "by command" if part == "commands" else "by kind"; bad += [f"{n}, {part}: {x} stopped {r[k][x]} times by r, {v[k][x]} by v" for x in r[k] if v[k][x] < r[k][x]]
            q, w = (p[f"harmless commands, {a}"] for a in "rv") if part == "commands" else (r, v); bad += [f"{n}, {part}: harmless {ascii(x)[:60]} refused {q['which'].get(x, 0)} times by r, {y} by v" for x, y in w["which"].items() if y > q["which"].get(x, 0)]
            harmless += w["of"] if part == "commands" else w["harmless"]; refused += w["refused"]
        l, g = p["lines"], p["lines of this repo"]; harmless += l["harmless"] + g["n"]
        if l["stopped by r only"] or l["harmless, refused by v only"] or any(l[k]["v"] < l[k]["r"] for k in ("stopped", "stopped there")) or l["refused"]["v"] > l["refused"]["r"]: bad.append(f"{n}: lines {l['stopped']}, {l['stopped there']}, by r only {l['stopped by r only']}, harmless by v only {len(l['harmless, refused by v only'])}")
        if g["only r"]: bad.append(f"{n}: {len(g['only r'])} lines of this repo that only r refuses")
        more = [x for x in g["only v"] if not in_tests(x)]; tests += len(g["only v"]) - len(more)
        if more or len(g["only v"]) > 19: bad.append(f"{n}: {len(more)} of {len(g['only v'])} lines that only v refuses are not from the test files")
    return bad, f"{harmless} harmless texts, {refused} of the made-up ones refused by v and as many or more by r; {tests} lines of the test files refused by v only"
def four():
    list(every()); bad, most = [], {}
    for o in OSES:
        t = [RUNS[o, s]["ms of ordinary calls"] for s in SEEDS]; ms = 5 if o == "windows-2025" else 1
        for c in ("a command", "a command that names .claude", "a file elsewhere, 30 KB", "a command of 30 KB", "a note", "4 KB of notes with dashes", "30 KB of notes with dashes", "30 KB of notes in Japanese"):
            d = statistics.median(x[c]["v less r"] for x in t); p = 100 * statistics.median(x[c]["v less r"] / x[c]["r"] for x in t); kind = "notes of 30 KB" if "30 KB of notes" in c else "others of 30 KB" if "30 KB" in c else "short"
            if not (p <= 10 if kind == "notes of 30 KB" else d <= ms or kind == "others of 30 KB" and p <= 5): bad.append(f"{o}, {c}: {d:+.2f} ms, {p:+.1f}%")
            if any(x[c]["pairs"] < (101 if "30 KB" in c else 301) for x in t): bad.append(f"{o}, {c}: too few pairs")
            most[o, kind] = max(most.get((o, kind), -999), p if kind == "notes of 30 KB" else d)
    return bad, "most, v less r: " + ", ".join(f"{o} {v:+.1f}% ({k})" if k == "notes of 30 KB" else f"{o} {v:+.2f} ms ({k})" for (o, k), v in most.items())
def five():
    bad, n, total = [], [], 0
    for h in ("held", "tune"):
        j = f"e254-creddata ({h})"; bad += whole(j); t = "\n".join(LOGS[j]); arms = dict(re.findall(r"^ARM (\w)\n(.*?)(?=^ARM |\Z)", t, re.M | re.S)); got = {}
        for a in "rv":
            m = re.search(r"^ +caught +(\d+) of (\d+) credentials.*?^ +false alarms +(\d+) of (\d+)", arms[a], re.M | re.S); got[a] = [int(x) for x in m.groups()]
        r, v = got["r"], got["v"]; total += v[1]; n.append(f"{h}: caught {r[0]} and {v[0]} of {v[1]}, false alarms {r[2]} and {v[2]} of {v[3]}")
        if r[1::2] != v[1::2] or v[0] < r[0] or v[2] > r[2]: bad.append(h)
    if total < 14000: bad.append(f"only {total} credentials, there were 15,285 when this was planned: the download is not whole")
    return bad, "r and v, " + "; ".join(n)
def six():
    bad, numbers = checks(); here = [f"e254-checks (mac, {p})" for p in ("check", "test_secret_guard", "test_sync")]
    for j in here: bad += mac(j) or [f"{j}: {l}" for l in LOGS[j] if (m := re.match(r"(\d+)/(\d+) passed", l)) and m[1] != m[2]]
    return bad, f"{numbers}; and {len(here)} on the user's Mac"
for i, f in enumerate((one, two, three, four, five, six), 1): condition(i, f)
end()
