"""Experiment 252: python3 judge.py <folder>. Applies the conditions of plan.md to the log files in the folder, one per job and named after it, as GitHub gives them for a whole run ("12_e252 macos-15.txt").
The jobs of checks.yml are judged too, so their logs belong in the same folder. For a trial with other seeds: SEEDS="1 2 3"."""
import collections, functools, itertools, json, os, re, statistics, sys
from pathlib import Path
SEEDS = [int(s) for s in os.environ.get("SEEDS", "8511 8512 8513").split()]; failed = []; PER = lambda job: 22      # the lines the probe writes for one seed
LOGS = {re.sub(r"^-?\d+_|\.(txt|log)$", "", f.name): f.read_text(encoding="utf-8", errors="replace") for f in Path(sys.argv[1]).iterdir() if f.is_file()}
@functools.lru_cache(None)
def whole(job, seed):
    """All the probe's lines of one job and seed. One too few or too many, one that cannot be read, or one that says broken is an error."""
    out = [json.loads(l[l.index('{"part"'):]) for l in LOGS[job].splitlines() if '{"part"' in l]; out = [d for d in out if int(d["seed"]) == seed]; assert len(out) == PER(job), f"{job}, seed {seed}: {len(out)} of {PER(job)} lines"
    for d in out: assert "broken" not in d, f"{job}, seed {seed}: broken"
    return out
def lines(job, seed, **want): return [d for d in whole(job, seed) if all(d.get(k) == v for k, v in want.items())]
def line(job, seed, **want): x = lines(job, seed, **want); assert len(x) == 1, f"{job}, seed {seed}, {want}: {len(x)} lines"; return x[0]
def condition(n, f):
    """F gives what was counted, and a list of what is wrong. Anything missing ends in an error, and that is a NO."""
    try: said, wrong = f()
    except Exception as e: said, wrong = "", [f"{type(e).__name__}: {e}"]
    if wrong: failed.append(n)
    print(f"condition {n}: {'NO' if wrong else 'yes'}, " + "; ".join([*([said] if said else []), *([f"{len(wrong)} wrong: " + " | ".join(map(str, wrong[:4]))] if wrong else [])]))
def checks():
    """Every job of checks.yml but the experiments' own: its log is there, ends, and has no error. docs may fail over the changelog alone."""
    s = next(p for p in Path(__file__).resolve().parents if (p / ".github").is_dir()).joinpath(".github/workflows/checks.yml").read_text(encoding="utf-8").split("\njobs:\n")[1]; names, wrong = [], []
    for job, body in re.findall(r"(?ms)^  ([\w-]+):(.*?)(?=^  [\w-]+:|\Z)", s):
        if re.match(r"e\d", job): continue
        lists = [[x.strip().strip('"') for x in l.split(",")] for l in re.findall(r"(?m)^        \w+: \[(.*?)\]", body)]; names += [f"{job} ({', '.join(c)})" for c in itertools.product(*lists)] if lists else [job]
    for n in names:
        t = LOGS.get(n, ""); bad = [x for x in re.findall(r"(?m)^\S* ?FAIL (.*)", t) if not x.startswith("changelog:")]
        if "Cleaning up orphan processes" not in t: wrong.append(n + ": no whole log")
        elif "##[error]" in t and (n != "docs" or bad or "FAIL changelog:" not in t): wrong.append(n + ": failed")
    return f"{len(names) - len(wrong)} of {len(names)} jobs", wrong
MACHINES = {"ubuntu-24.04": "bash", "ubuntu-26.04": "bash", "macos-15": "bash", "windows git-bash": "bash", "windows powershell-7": "PowerShell 7", "windows powershell-5.1": "PowerShell 5.1"}
def slowed(job, seed, part, arm, shell):
    """The five lines of one arm: as they are, slowed three times by 12 to 22 seconds, and once by 36."""
    x = lines(job, seed, part=part, arm=arm); by = sorted(d["by seconds"] for d in x); assert len(by) == 5 and by[0] == 0 and by[4] == 36 and all(12 <= b <= 22 for b in by[1:4]), f"{job}, seed {seed}, {part}, {arm}: slowed by {by}"
    for d in x: assert d["asked"] == 5 and d["shell"] == shell, f"{job}, seed {seed}, {part}, {arm}: asked {d['asked']}, {d['shell']}"
    return x
def writes(d, kind): x = [w for w in d["writes"] if w["write"].startswith(kind + " ")]; assert len(x) == 2, f"{kind}: {len(x)} writes"; return x
RUNS = [(m, s) for m in MACHINES for s in SEEDS]; sl = lambda part, arm, ms=RUNS: [(f"{m} {s} by {d['by seconds']}", d) for m, s in ms for d in slowed(f"e252 {m}", s, part, arm, MACHINES[m])]
def count(name, part, arm, kind, low, high, want, ms=RUNS):
    """How many writes of a kind ended as wanted, in the sessions slowed by LOW to HIGH seconds."""
    x = [(where, w) for where, d in sl(part, arm, ms) if low <= d["by seconds"] <= high for w in writes(d, kind)]; assert x; bad = [f"{name}, {where}, {w['write']}" for where, w in x if not want(w)]; return f"{name} {len(x) - len(bad)} of {len(x)}", bad
def both(*a): return ", ".join(x[0] for x in a), sum((x[1] for x in a), [])
def files():
    x = [(m, s, line(f"e252 {m}", s, part="files")) for m, s in RUNS]
    return f"{len(x)} runs", [f"{m} {s}" for m, s, d in x if d["seconds of the guard, r and v"] != [[10], [30]] or d["changed"] != ["hooks/hooks.json", "hooks/secret-guard.sh", "hooks/win/secret-guard.ps1"]]
def ordinary():
    said, wrong = [], []
    for m in MACHINES:
        x = [line(f"e252 {m}", s, part="ordinary") for s in SEEDS]; r, v = (statistics.median(d[a]["ms of the guard"] for d in x) for a in "rv"); said.append(f"{m} {r:g} and {v:g} ms")
        if any(d[a]["tried"] != 12 or d[a]["written"] != 12 for d in x for a in "rv"): wrong.append(m + ": a note not written")
        if v > r + max(.15 * r, 20): wrong.append(m + ": slower")
    return ", ".join(said), wrong
there = lambda w: w["in the file"] is True; gone = lambda w: w["in the file"] is False; BASH = [(m, s) for m, s in RUNS if MACHINES[m] == "bash"]
condition(1, files)
condition(2, lambda: count("v stopped a key", "slowed", "v", "key", 0, 22, gone))
condition(3, lambda: count("r let a slowed key through, cancelled", "slowed", "r", "key", 12, 22, lambda w: there(w) and w["guard"] == ["cancelled, said nothing"]))
condition(4, ordinary)
condition(5, lambda: count("v wrote a harmless note", "slowed", "v", "plain", 0, 22, there))
condition(6, lambda: both(count("told lines kept in v", "ask mode", "v", "told", 0, 22, gone, BASH), count("lost in r when slowed", "ask mode", "r", "told", 12, 22, there, BASH), count("kept in r at normal speed", "ask mode", "r", "told", 0, 0, gone, BASH)))
condition(7, checks)
print("FAILED: " + ", ".join(map(str, failed)) if failed else "ALL HOLD")
