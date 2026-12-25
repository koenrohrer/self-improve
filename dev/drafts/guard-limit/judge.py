"""Experiment 305: python3 judge.py <folder>. Applies the conditions of plan.md to the logs in the folder, one per job and named after it, as GitHub gives them for a whole run ("12_guard-limit macos-15, 9721.txt").
The jobs of checks.yml are judged too, so their logs belong in the same folder. For a trial with other seeds: SEEDS="1 2 3"."""
import functools, itertools, json, os, re, statistics, sys
from pathlib import Path
SEEDS = [int(s) for s in os.environ.get("SEEDS", "9721 9722 9723").split()]; failed = []; LOADS = [0, 2, 4]
LOGS = {re.sub(r"^-?\d+_|\.(txt|log)$", "", f.name): f.read_text(encoding="utf-8", errors="replace") for f in Path(sys.argv[1]).iterdir() if f.is_file()}
MACHINES = {"ubuntu-24.04": ["bash"], "ubuntu-26.04": ["bash"], "macos-15": ["bash"], "windows-2025": ["Git Bash", "PowerShell 7", "PowerShell 5.1"]}; PLACES = [(m, s) for m, x in MACHINES.items() for s in x]
CHANGED = ["hooks/lib/own.sh", "hooks/secret-guard.sh", "hooks/win/find-secret.ps1", "hooks/win/own.ps1", "hooks/win/secret-guard.ps1"]
MANY = {"note": 12, "harmless": 3}
@functools.lru_cache(None)
def lines(m, seed):
    """All lines of one job. One too few or too many is an error."""
    x = [json.loads(l[l.index('{"part"'):]) for l in LOGS[f"guard-limit {m}, {seed}"].splitlines() if '{"part"' in l]; assert all(d["seed"] == seed for d in x) and [d["part"] for d in x if d["part"] != "asked"] == ["files", "end"] and x[-1]["loads"] == LOADS, f"{m}, seed {seed}: not whole"
    for shell in MACHINES[m]:
        for load in LOADS:
            for what in ("harmless", "key", "told", "too long", *(("note", "own save" if "Bash" in shell or shell == "bash" else "copilot") if load == 0 else ())):
                for arm in "rv": n = sum(d["part"] == "asked" and (d["shell"], d["load"], d["what"], d["arm"]) == (shell, load, what, arm) for d in x); assert n == MANY.get(what, 1), f"{m}, seed {seed}, {shell}, {load}, {what}, {arm}: {n} lines"
    return x
def asked(arm, what, load=LOADS, places=PLACES): return [(f"{m} {seed}, {s}, load {d['load']}, {d['what']}", d) for m, s in places for seed in SEEDS for d in lines(m, seed) if d["part"] == "asked" and d["shell"] == s and d["arm"] == arm and d["what"] in what and d["load"] in load]
def condition(n, f):
    """F gives what was counted, and a list of what is wrong. Anything missing ends in an error, and that is a NO."""
    try: said, wrong = f()
    except Exception as e: said, wrong = "", [f"{type(e).__name__}: {e}"]
    if wrong: failed.append(n)
    print(f"condition {n}: {'NO' if wrong else 'yes'}, " + "; ".join([*([said] if said else []), *([f"{len(wrong)} wrong: " + " | ".join(map(str, wrong[:4]))] if wrong else [])]))
def bad(x, good): assert x; return [f"{w}: {d['said']} after {d['s']} s" for w, d in x if not good(d)]
def files():
    x = [(m, s, lines(m, s)[0]) for m in MACHINES for s in SEEDS]; return f"{len(x)} runs", [f"{m} {s}" for m, s, d in x if d["changed"] != CHANGED or d["limits"] != {"r": [[7], [7], [], [7], [7]], "v": [[15], [15], [15], [15], [7]]} or d["waits"] != {"r": [30], "v": [30]}]
late = lambda x: sum(d["said"] == "late" for _, d in x)
def needed(): x = asked("r", ["harmless"], [2, 4]); n = late(x); return f"r refused {n} of {len(x)} harmless texts as too long on a loaded machine", [] if n else ["r refused none: the longer limit is not needed"]
def clean():
    said, wrong = [], bad(asked("r", ["harmless"], [0]) + asked("v", ["harmless"], [0, 2]), lambda d: d["said"] == "allowed") + bad(asked("r", ["harmless"], [2, 4]) + asked("v", ["harmless"], [4]), lambda d: d["said"] in ("allowed", "late"))
    for p in PLACES:
        r, v = (late(asked(a, ["harmless"], [2, 4], [p])) for a in "rv"); said.append(f"{p[0]} {p[1]} {r} and {v}"); wrong += [f"{p[0]} {p[1]}: more than in r"] if v > r else []
    r, v = (late(asked(a, ["harmless"], [2, 4])) for a in "rv"); return "harmless texts refused as too long, r and v: " + ", ".join(said), wrong + ([] if v < r else ["not fewer than in r"])
def in_time(): x = [y for a in "rv" for y in asked(a, ["note", "harmless", "key", "told", "too long"])]; w = max((y for y in x if y[1]["arm"] == "v"), key=lambda y: y[1]["s"]); return f"the slowest answer in v took {w[1]['s']} s ({w[0]})", bad(x, lambda d: d["said"] != "no answer" and d["s"] <= 25)
def held(): x = [y for a in "rv" for y in asked(a, ["key", "told", "too long"])]; return f"{len(x)} texts with a key or over a told line", bad(x, lambda d: d["said"] in {"key": ("a secret", "late"), "told": ("told", "late"), "too long": ("a secret", "late")}[d["what"]])
def others(): x = [y for a in "rv" for y in asked(a, ["own save", "copilot"], [0])]; return f"{len(x)} calls, the slowest {max(d['s'] for _, d in x)} s", bad(x, lambda d: d["said"] == "late" and d["s"] <= 10)
def ordinary():
    said, wrong = [], bad(asked("r", ["note"]) + asked("v", ["note"]), lambda d: d["said"] == "allowed")
    for p in PLACES:
        mid = {a: 1000 * statistics.median(d["s"] for seed in SEEDS for d in [d for d in lines(p[0], seed) if d["part"] == "asked" and d["what"] == "note" and d["shell"] == p[1] and d["arm"] == a][1:]) for a in "rv"}
        said.append(f"{p[0]} {p[1]} {mid['r']:.0f} and {mid['v']:.0f} ms"); wrong += [f"{p[0]} {p[1]}: slower"] if mid["v"] > mid["r"] + max(.1 * mid["r"], 20) else []
    return ", ".join(said), wrong
def checks():
    """Every job of checks.yml but the experiment's own: its log is there, ends, and has no error. docs may fail over the changelog alone."""
    s = next(p for p in Path(__file__).resolve().parents if (p / ".github").is_dir()).joinpath(".github/workflows/checks.yml").read_text(encoding="utf-8").split("\njobs:\n")[1]; names, wrong = [], []
    for job, body in re.findall(r"(?ms)^  ([\w-]+):(.*?)(?=^  [\w-]+:|\Z)", s):
        if "dev/drafts/" in body: continue      # the job of an experiment: this one, judged above, or a neighbour
        lists = [[x.strip().strip('"') for x in l.split(",")] for l in re.findall(r"(?ms)^        \w+:(?: *#[^\n]*)?\s*\[(.*?)\]", body)]; names += [f"{job} ({', '.join(c)})".replace("/", "_") for c in itertools.product(*lists)] if lists else [job]
    for n in names:
        t = LOGS.get(n, ""); wrong_ = [x for x in re.findall(r"(?m)^\S* ?FAIL (.*)", t) if not x.startswith("changelog:")]
        if "Cleaning up orphan processes" not in t: wrong.append(n + ": no whole log")
        elif "##[error]" in t and (n != "docs" or wrong_ or "FAIL changelog:" not in t): wrong.append(n + ": failed")
    return f"{len(names) - len(wrong)} of {len(names)} jobs", wrong
for n, f in enumerate((files, needed, clean, in_time, held, others, ordinary, checks), 1): condition(n, f)
try:      # told, no condition: the price, and refusals of v that the 15 seconds do not explain (in PowerShell one pattern that takes 1.5 s ends in the same words)
    for a in "rv": x = asked(a, ["too long"]); print(f"a text that is too long, {a}: refused after {statistics.median(d['s'] for _, d in x)} s, the middle of {len(x)}")
    print("v refused as too long before 14 s: " + (", ".join(w for w, d in asked("v", ["harmless", "key", "told", "too long"]) if d["said"] == "late" and d["s"] < 14) or "none"))
except Exception as e: print("not told:", e)
print("FAILED: " + ", ".join(map(str, failed)) if failed else "ALL HOLD")
