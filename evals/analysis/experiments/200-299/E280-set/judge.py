"""Applies the conditions of plan.md to the logs of one run of the checks workflow with run.yml in it. python3 judge.py <folder>
The folder holds one log per job, named after the job, with or without a number and "_" before it: "eMMM-meaning (windows-2025, 8301)" and so on, a number for MMM too, and the jobs of checks.yml, which condition 11 reads.
Signs that a file name cannot hold may be replaced by others. The log of a check that was started again lies beside the first one, with " again" after the job's name; both results are printed.
Something missing or broken is a NO. The last line is ALL HOLD or FAILED with the numbers."""
import json, re, statistics, sys
from pathlib import Path
SYSTEMS, WRITERS = ("windows-2025", "ubuntu-26.04", "macos-15"), ("opus", "sonnet")
PARTS = {"set", "version", "counts r", "counts t", "time", "long first", "long later", "time to save"} | {f"{p} {w}" for w in WRITERS for p in ("counts r", "counts t", "time")}
CHECKS = [f"scripts ({s}, {p})" for s in ("ubuntu-26.04", "ubuntu-24.04", "macos-15") for p in ("test_si", "test_secret_guard", "test_import", "test_team", "test_track", "test_stale", "test_try", "test_sync", "test_meaning", "test_first_note", "test_real")] \
    + [f"hook-text ({s})" for s in ("ubuntu-24.04", "macos-15", "windows-2025")] + [f"windows ({p})" for p in ("check", "test_secret_guard", "test_sync")] \
    + [f"windows-without-git-bash ({p})" for p in ("both", "locks", "alone", "app")] + [f"copilot-windows ({p})" for p in ("hooks 5.1", "hooks 7", "app", "app-without-pwsh")]
plain = lambda name: re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
logs = {plain(re.sub(r"^-?\d+_|\.(log|txt)$", "", f.name)): f.read_text(encoding="utf-8", errors="replace") for f in Path(sys.argv[1]).iterdir() if f.is_file()}
runs, broken = {}, []
for name, text in logs.items():
    m = re.fullmatch(r"e(?:mmm|\d+)-meaning-(.+)-(\d+)", name)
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
if len({p["set"].get("folder", p["set"]["trial"]) for p in runs.values()}) != 1: broken.append("not the same set in every run")
if len({(p["version"]["r"], p["version"]["v"]) for p in runs.values()}) != 1: broken.append("not the same two commits in every run")

def each(rule):
    """rule for every run: (holds, numbers), the numbers once if they are the same everywhere"""
    got = [rule(p) for _, p in sorted(runs.items())]
    return all(g[0] for g in got), "; ".join(dict.fromkeys(g[1] for g in got))
def by(p, arm): return [p[f"counts {arm} {w}"] for w in WRITERS]          # one count for each writer of the examples
single = lambda c: c["ordinary"] + c["ordinary, longer"]
def pairs(p, value): return [(value(r), value(t)) for r, t in zip(by(p, "r"), by(p, "t"))]
def show(v): return ", ".join(f"{w} {r} -> {s}" for w, (r, s) in zip(WRITERS, v))
def total(v): return sum(r for r, _ in v), sum(s for _, s in v)
def median(system, value): return statistics.median(value(p) for (s, _), p in runs.items() if s == system)
def one():
    def rule(p): v = pairs(p, lambda c: c["found"]); x = p["set"]; return all(s >= 70 for _, s in v) and x["requests"] == x["by the second writer"] == 100 and x["requests that share a word"] == x["notes without their eight"] == 0, show(v) + " of 100"
    return each(rule)
def two():
    def rule(p): v = pairs(p, single); r, s = total(v); return s <= r and p["set"]["ordinary requests"] + p["set"]["longer ordinary requests"] == 200, show(v) + f" of 200, together {r} -> {s}, without words {single(p['counts r'])}"
    return each(rule)
def three():
    def rule(p): v = pairs(p, lambda c: c["six ordinary in one"]); r, s = total(v); return s <= r, show(v) + f" of 100, together {r} -> {s}"
    return each(rule)
def four():
    def rule(p): v = pairs(p, lambda c: c["wrong"]); r, s = total(v); return s <= r, show(v) + f", together {r} -> {s}"
    return each(rule)
def five():
    def rule(p): v = pairs(p, lambda c: c["same"]); r, s = total(v); return s >= r - 3, show(v) + f" of 60, together {r} -> {s}"
    return each(rule)
def six():
    def rule(p): v = pairs(p, lambda c: c["found, second writer"]); return all(s >= r for r, s in v), show(v) + " of 100"
    return each(rule)
def seven():
    def rule(p):
        f, n = (pairs(p, k) for k in (lambda c: c["found"] + c["found, second writer"], single)); return total(f)[1] >= total(f)[0] - 8 and total(n)[1] <= total(n)[0] + 4, f"found of 200: {show(f)}; ordinary of 200: {show(n)}"
    return each(rule)
def eight():
    keys = ("found", "found, second writer", "same", "ordinary", "ordinary, longer"); return each(lambda p: ([p["counts r"][k] for k in keys] == [p["counts t"][k] for k in keys], f"r {[p['counts r'][k] for k in keys]}, t {[p['counts t'][k] for k in keys]}"))
def nine():
    kinds = ("time", "time opus", "time sonnet"); ms = {s: [median(s, lambda p: p[k]["ms more"]) for k in kinds] for s in SYSTEMS}; longer = sum(p[k]["longer texts"] for p in runs.values() for k in kinds)
    return all(m <= (3 if "windows" in s else 1) for s in SYSTEMS for m in ms[s]) and longer == 0, f"ms more without words, opus, sonnet: {ms}, longer texts {longer}"
def ten():
    more = {s: [round(median(s, lambda p: p[f"long {k}"]["s t"] - p[f"long {k}"]["s r"]), 2) for k in ("first", "later")] for s in SYSTEMS}; save = {s: median(s, lambda p: p["time to save"]["ms more"]) for s in SYSTEMS}
    return all(m <= .1 for s in SYSTEMS for m in more[s]) and all(m <= (200 if "windows" in s else 60) for s, m in save.items()), f"s more for 40,000 letters, first and later: {more}; ms more to save a note: {save}"
def good_log(t):
    passed = t and re.findall(r"\b(\d+)/(\d+) passed|\b\d+ passed, (\d+) failed|\"failed\": ?(\d+)", t)
    return bool(passed) and "##[error]" not in t and "Cleaning up orphan processes" in t and all(a == b and (c or d or "0") == "0" for a, b, c, d in passed)
PAGE = "page: nine full files and a 1,500-line log build in under a second"      # the one limit on time of test_si in code that this change does not touch. The check writes what it took, in ms, on the line below
def page_time(name, t):
    """For a failed test_si, which windows (check) runs too: its FAIL lines with what stands below each, and whether the only ones are PAGE with a second or more. A line that just names a time, as "within 5 seconds", is not enough."""
    rows = [re.sub(r"^\ufeff?\S+Z ", "", x) for x in t.splitlines()]; got = [(x, (rows[i + 1:] or [""])[0].strip()) for i, x in enumerate(rows) if x.startswith("FAIL")]
    long = lambda below: bool(re.fullmatch(r"\d+ ms", below)) and int(below.split()[0]) >= 1000; own = lambda x, below: x[5:].strip() == PAGE and long(below)
    if "test_si" in name: n = re.findall(r"\b(\d+)/(\d+) passed", t); return [f"{x.strip()[:300]} {b[:80]}" for x, b in got], len(n) == 1 and int(n[0][1]) - int(n[0][0]) == len(got) == 1 and own(*got[0])
    return [f"{x.strip()[:300]} {b[:80]}" for x, b in got], bool(got) and all(own(x, b) or re.search(r"\d\.\d+ ?s\b", x) for x, b in got)
def only_time(name, t):
    """The lines a failed check gives, and whether each names a time. Whether they are limits on time in code that this change does not touch has to be read: they are printed."""
    if "test_si" in name or name == "windows (check)" and "maximum execution time" not in t: return page_time(name, t)
    lines = [x.strip()[:300] for x in re.findall(r"(?m)^(?:\S+Z)? *(FAIL.*|.*exceeded the maximum execution time.*)", t)]
    return lines, bool(lines) and "test_meaning" not in name and all(re.search(r"\d ?(?:s|ms|seconds)\b|maximum execution time", x) for x in lines)
def eleven():
    bad = []
    for name in CHECKS:
        t, second = logs.get(plain(name)), logs.get(plain(name + " again"))
        if t and good_log(t): continue
        lines, timed = only_time(name, t or ""); print(f"{name}: first {'failed' if t else 'has no log'} {lines}, again {'not run' if second is None else 'passed' if good_log(second) else 'failed'}")
        if not (t and timed and second and good_log(second)): bad.append(name + (" failed" if t else " has no log") + (", on a time alone: start it again once" if timed and second is None else ""))
    same, most = all(p["version"]["the checkout has v's plugin"] is True for p in runs.values()), max(p["version"]["lines of the longest part"] for p in runs.values())
    return not bad and same and most <= 600, f"{len(CHECKS) - len(bad)} of {len(CHECKS)} jobs passed{': ' + ', '.join(bad[:5]) + (' ...' if len(bad) > 5 else '') if bad else ''}; they ran on v's plugin: {'yes' if same else 'no'}; longest part {most} lines"

failed = []
for v in {(p["version"]["r"], p["version"]["v"]) for p in runs.values()}: print("r", v[0], "v", v[1], "seeds", *sorted({seed for _, seed in runs}))
for b in broken: print("broken:", b)
for n, rule in enumerate((one, two, three, four, five, six, seven, eight, nine, ten, eleven), 1):
    try: good, text = rule()
    except Exception as e: good, text = False, f"cannot be read: {e!r}"
    good = bool(good and runs and not broken)
    if not good: failed.append(n)
    print(f"condition {n}: {'yes' if good else 'NO'}, {text}")
print("the set the rule was chosen on" if any(p["set"]["trial"] for p in runs.values()) else "the held-back set: " + min(p["set"]["folder"] for p in runs.values()))
print("FAILED: " + ", ".join(map(str, failed)) if failed else "ALL HOLD")
