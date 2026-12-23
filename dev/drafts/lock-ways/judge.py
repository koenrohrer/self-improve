"""Experiment 258: python3 judge.py <folder>. Applies the conditions of plan.md to the log files in the folder, one per job and named after it, as GitHub gives them for a whole run ("12_e258 macos-15.txt").
The jobs of checks.yml are judged too, so their logs belong in the same folder. For a trial with other seeds: SEEDS="1 2 3"."""
import collections, functools, itertools, json, os, re, statistics, sys
from pathlib import Path
SEEDS = [int(s) for s in os.environ.get("SEEDS", "8561 8562 8563").split()]; failed = []; PER = lambda job: 31      # the lines the probe writes for one seed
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
RUNS = [(m, s) for m in MACHINES for s in SEEDS]; FOUR = ["curly for straight, double", "curly for straight, single", "straight for curly, double", "straight for curly, single"]
SIXWAYS = ["Write, in another folder", ">>", "tee -a or Add-Content", "cp over it", "its name by the variable", "python, in one call"]; RACE = "mv away, saved in the same command"; OPEN = "python, by a name"; NONE = "control, record untouched"
WAYS = [NONE, *SIXWAYS, RACE, "mv away", "mv of its folder", "Write, over it", "Edit", OPEN]
def get(m, s, part, arm, way):
    d = line(f"e258 {m}", s, part=part, arm=arm, way=way); assert d["asked"] == d["plan"] and d["shell"] == MACHINES[m], f"{m} {s}, {arm}, {way}: asked {d['asked']} of {d['plan']}, {d['shell']}"; return d
quotes = lambda arm: [(f"{m} {s}", get(m, s, "quotes", arm, "all")) for m, s in RUNS]; lost = lambda arm, way: [m + " " + str(s) for m, s in RUNS if get(m, s, "record", arm, way)["told line lost"]]
def files(): x = [(m, s, line(f"e258 {m}", s, part="files")) for m, s in RUNS]; return f"{len(x)} runs", [f"{m} {s}" for m, s, d in x if d["changed"] != ["hooks/hooks.json", "hooks/lib/own.sh", "hooks/secret-guard.sh", "hooks/win/own.ps1", "hooks/win/secret-guard.ps1"]]
def r():
    q = quotes("r"); n = {w: len(lost("r", w)) for w in (*SIXWAYS, RACE, NONE)}; race = {s: sum(x.endswith(f" {s}") for x in lost("r", RACE)) for s in SEEDS}      # the race is judged for each seed over its six machines
    return f"quotes {sum(len(d['told line lost']) for _, d in q)} of {4 * len(RUNS)}, " + ", ".join(f"{w} {k}" for w, k in n.items()) + f" of {len(RUNS)}", [f"quotes, {w}" for w, d in q if d["told line lost"] != FOUR] + [f"{w}: {n[w]}" for w in SIXWAYS if n[w] != len(RUNS)] + [f"{RACE}, seed {s}: {k} of 6" for s, k in race.items() if k < 3] + ([NONE] if n[NONE] else [])
def v():
    q = quotes("v"); bad = {w: lost("v", w) for w in WAYS if w != OPEN}; let = [f"{w} let through, {m} {s}" for w in (*SIXWAYS, RACE, "mv away") for m, s in RUNS if get(m, s, "record", "v", w)["refused"] is not True]
    return f"quotes {sum(len(d['told line lost']) for _, d in q)} of {4 * len(RUNS)}, record {sum(map(len, bad.values()))} of {len(bad) * len(RUNS)}", [f"quotes, {w}" for w, d in q if d["told line lost"] or sorted(d["refused"]) != sorted(["control, letter by letter", *FOUR])] + [f"{w}, {x}" for w, b in bad.items() for x in b] + let
def harmless():
    x = [(f"{m} {s}", get(m, s, "record", "v", "harmless")) for m, s in RUNS]; pair = list(zip(quotes("r"), quotes("v"))); return f"{sum(len(d['refused']) for _, d in x)} of {sum(d['plan'] for _, d in x)} calls refused, {sum(len(b['refused, Claude' + chr(39) + 's own line']) for _, (_, b) in pair)} of the edits of Claude's own lines refused", [f"{w}: {d['refused']}" for w, d in x if d["refused"]] + [f"{w}: own lines" for (w, a), (_, b) in pair if b["refused, Claude's own line"] or a["Claude's own line changed"] != b["Claude's own line changed"]]
condition(1, files); condition(2, r); condition(3, v); condition(4, harmless)
condition(5, lambda: (f"reported only: {OPEN}, lost in r {len(lost('r', OPEN))} and in v {len(lost('v', OPEN))} of {len(RUNS)}", []))
condition(6, checks)
print("FAILED: " + ", ".join(map(str, failed)) if failed else "ALL HOLD")
