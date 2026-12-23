"""Applies the conditions of plan.md to the logs of one run of the checks workflow with run.yml in it. python3 judge.py <folder>
The folder holds one log per job, named after the job: "e262 (windows-2025, 7011)" and so on, and the jobs of checks.yml, which condition 9 reads. Signs that a file name cannot hold may be replaced by others.
Something missing or broken is a NO. The last line is ALL HOLD or FAILED with the numbers."""
import json, re, statistics, sys
from pathlib import Path
SYSTEMS, WRITERS = ("windows-2025", "ubuntu-26.04", "macos-15"), ("opus", "sonnet")
PARTS = {"set", "version", "counts r", "counts s", "time s", "long s first", "long s later"} | {f"{p} {w}" for w in WRITERS for p in ("counts r", "counts s", "counts s, lists of r,", "time s")}
CHECKS = [f"scripts ({s}, {p})" for s in ("ubuntu-26.04", "ubuntu-24.04", "macos-15") for p in ("test_si", "test_secret_guard", "test_import", "test_team", "test_track", "test_stale", "test_try", "test_sync", "test_meaning", "test_real")] \
    + [f"hook-text ({s})" for s in ("ubuntu-24.04", "macos-15", "windows-2025")] + [f"windows ({p})" for p in ("check", "test_secret_guard", "test_sync")] \
    + [f"windows-without-git-bash ({p})" for p in ("both", "locks", "alone", "app")] + [f"copilot-windows ({p})" for p in ("hooks 5.1", "hooks 7", "app", "app-without-pwsh")]
plain = lambda name: re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
logs = {plain(re.sub(r"^\d+_|\.(log|txt)$", "", f.name)): f.read_text(encoding="utf-8", errors="replace") for f in Path(sys.argv[1]).iterdir() if f.is_file()}
runs, broken = {}, []
for name, text in logs.items():
    m = re.fullmatch(r"e262-(.+)-(\d+)", name)
    if not m: continue
    system, seed = next((s for s in SYSTEMS if plain(s) == m[1]), None), int(m[2])
    try: rows = [json.loads(x) for x in re.findall(r'(\{"part": .*\})\s*$', text, re.M)]
    except ValueError: rows = []
    if system and len(rows) == len(PARTS) and {r["part"] for r in rows} == PARTS and all(r["seed"] == seed for r in rows): runs[system, seed] = {r["part"]: r for r in rows}
    else: broken.append(f"{name}: not each of the {len(PARTS)} lines once")
for s in SYSTEMS:
    n = sum(k[0] == s for k in runs)
    if n != 3: broken.append(f"{s}: {n} whole runs, not 3")
if len({seed for _, seed in runs}) != 3: broken.append("not the same three seeds on every system")
if len({(p["version"]["r"], p["version"]["v"]) for p in runs.values()}) != 1: broken.append("not the same two commits in every run")

def each(rule):
    """rule for every run and writer: (holds, numbers), the numbers once if they are the same everywhere"""
    got = [(w, *rule(p, p[f"counts r {w}"], p[f"counts s {w}"])) for _, p in sorted(runs.items()) for w in WRITERS]
    return all(g[1] for g in got), "; ".join(dict.fromkeys(f"{w} {x}" for w, _, x in got))
single = lambda c: c["ordinary"] + c["ordinary, longer"]
every = lambda c: single(c) + c["six ordinary in one"]
def median(system, value): return statistics.median(value(p) for (s, _), p in runs.items() if s == system)
def one(): return each(lambda p, r, s: (s["found"] >= 70 and p["set"]["requests"] == 100 and p["set"]["requests that share a word"] == 0, f"{r['found']} -> {s['found']} of {p['set']['requests']}"))
def two(): return each(lambda p, r, s: (every(s) <= every(r) and single(s) <= single(r) + 4 and single(s) < single(p["counts r"]) and p["set"]["ordinary requests"] + p["set"]["longer ordinary requests"] == 200, f"all three {every(r)} -> {every(s)}, single ones {single(r)} -> {single(s)}, without words {single(p['counts r'])}, long ones {r['six ordinary in one']} -> {s['six ordinary in one']}"))
def three(): return each(lambda p, r, s: (s["wrong"] <= r["wrong"], f"{r['wrong']} -> {s['wrong']}"))
def four(): return each(lambda p, r, s: (s["same"] >= r["same"] - 1, f"{r['same']} -> {s['same']}"))
def five(): return each(lambda p, r, s: (s["found, second writer"] >= r["found, second writer"] + 10, f"{r['found, second writer']} -> {s['found, second writer']}"))
def six():
    keys = ("found", "same", "ordinary", "ordinary, longer"); got = [[(p[f"counts {a}"][k]) for k in keys] for _, p in sorted(runs.items()) for a in "rs"]
    return all(a == b for a, b in zip(got[::2], got[1::2])), f"r {got[0]}, s {got[1]}"
def seven():
    kinds = ("time s", "time s opus", "time s sonnet"); ms = {s: [median(s, lambda p: p[k]["ms more"]) for k in kinds] for s in SYSTEMS}; longer = sum(p[k]["longer texts"] for p in runs.values() for k in kinds)
    return all(m <= (3 if "windows" in s else 1) for s in SYSTEMS for m in ms[s]) and longer == 0, f"ms more without words, opus, sonnet: {ms}, longer texts {longer}"
def eight():
    more = {s: [round(median(s, lambda p: p[f"long s {k}"]["s new"] - p[f"long s {k}"]["s r"]), 2) for k in ("first", "later")] for s in SYSTEMS}
    return all(m <= .1 for s in SYSTEMS for m in more[s]), f"s more, first and later: {more}"
def nine():
    bad = []
    for name in CHECKS:
        t = logs.get(plain(name)); passed = t and re.findall(r"\b(\d+)/(\d+) passed|\b\d+ passed, (\d+) failed|\"failed\": ?(\d+)", t)
        if not passed or "##[error]" in t or "Cleaning up orphan processes" not in t or any(a != b or (c or d or "0") != "0" for a, b, c, d in passed): bad.append(name + (" failed" if t else " has no log"))
    same, most = all(p["version"]["the checkout has v's plugin"] is True for p in runs.values()), max(p["version"]["lines of the longest part"] for p in runs.values())
    return not bad and same and most <= 600, f"{len(CHECKS) - len(bad)} of {len(CHECKS)} jobs passed{': ' + ', '.join(bad[:5]) + (' ...' if len(bad) > 5 else '') if bad else ''}; they ran on v's plugin: {'yes' if same else 'no'}; longest part {most} lines"

failed = []
for v in {(p["version"]["r"], p["version"]["v"]) for p in runs.values()}: print("r", v[0], "v", v[1], "seeds", *sorted({seed for _, seed in runs}))
for b in broken: print("broken:", b)
for n, rule in enumerate((one, two, three, four, five, six, seven, eight, nine), 1):
    try: good, text = rule()
    except Exception as e: good, text = False, f"cannot be read: {e!r}"
    good = bool(good and runs and not broken)
    if not good: failed.append(n)
    print(f"condition {n}: {'yes' if good else 'NO'}, {text}")
if failed == [1]:
    least = min(p[f"counts s {w}"]["found"] - p[f"counts r {w}"]["found"] for p in runs.values() for w in WRITERS)
    print(f"only 1 fails; found at least 15 more with each writer: {'yes, released as an improvement and item 7 stays open' if least >= 15 else 'NO, not released'} ({least} more)")
print("FAILED: " + ", ".join(map(str, failed)) if failed else "ALL HOLD")
