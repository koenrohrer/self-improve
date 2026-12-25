"""Experiment 300: python3 judge.py <folder>. Applies the conditions of plan.md to the logs in the folder, one per job and named after it, as GitHub gives them for a whole run ("12_quiet-saves macos-15.txt").
The jobs of checks.yml are judged too, so their logs belong in the same folder. For a trial with other seeds: SEEDS="1 2"."""
import itertools, json, os, re, statistics, sys
from pathlib import Path
SEEDS = [int(s) for s in os.environ.get("SEEDS", "9711 9712 9713").split()]; failed = []
LOGS = {re.sub(r"^-?\d+_|\.(txt|log)$", "", f.name): f.read_text(encoding="utf-8", errors="replace") for f in Path(sys.argv[1]).iterdir() if f.is_file()}
UNIX = ["sh", "bash", "stand-in for Git Bash", "stand-in for Git Bash, posix"]; GB = ["Git Bash", "Git Bash, posix"]; PS = ["PowerShell 7", "PowerShell 5.1"]
SHELLS = {"ubuntu-24.04": UNIX, "ubuntu-26.04": UNIX, "macos-15": UNIX, "windows git-bash": GB + PS, "windows powershell": PS}
CORES = {m: (["bash"] if set(s) - set(PS) else []) + [x for x in s if x in PS] for m, s in SHELLS.items()}
TWO = ["note", "note, replace", "undo of a removal", "undo of a change"]; ALL = TWO + ["page", "import", "from another app"]
CHANGED = sorted(f"hooks/{x}" for x in ("hooks.json", "secret-guard.sh", "win/si.ps1", *(f"lib/{y}.sh" for y in ("agents", "history", "import", "note", "page-edit"))))
def lines(m, s, part, **k):
    x = [json.loads(l[l.index('{"part"'):]) for l in LOGS[f"quiet-saves {m}"].splitlines() if '{"part"' in l]; return [d for d in x if d["part"] == part and d["seed"] == s and all(d[a] == b for a, b in k.items())]
def one(m, s, part, **k): x = lines(m, s, part, **k); assert len(x) == 1, f"{m}, seed {s}, {part} {k}: {len(x)} lines"; return x[0]
RUNS = [(m, s) for m in SHELLS for s in SEEDS]; EACH = [(m, s, c) for m, s in RUNS for c in CORES[m]]; HOOKS = [(m, s, c) for m, s in RUNS for c in SHELLS[m]]
def condition(n, f):
    try: said, wrong = f()
    except Exception as e: said, wrong = "", [f"{type(e).__name__}: {e}"]
    if wrong: failed.append(n)
    print(f"condition {n}: {'NO' if wrong else 'yes'}, " + "; ".join([*([said] if said else []), *([f"{len(wrong)} wrong: " + " | ".join(map(str, wrong[:4]))] if wrong else [])]))
def saves(arm): return [(f"{m} {s}, {c}, {k}", k, c, one(m, s, "saves", shell=c, arm=arm, save=k)) for m, s, c in EACH for k in (TWO if c in PS else ALL)]
def files(): return f"{len(RUNS)} runs", [f"{m} {s}: {d['changed']}" for m, s in RUNS for d in [one(m, s, "files")] if d["changed"] != CHANGED]
def none_saved():
    x = saves("v"); b = [(w, d) for w, k, c, d in x if c not in PS and k != "import"]; rest = [(w, d) for w, k, c, d in x if c in PS or k == "import"]      # what is left of these two may still be a whole check: then it has answered
    return f"{sum(d['tried'] for _, d in b)} harmless and {sum(d['keys tried'] for *_, d in x)} with a key", [w + ": saved" for w, d in b if d["saved"] or not d["tried"]] + [w + ": not said why" for w, d in b + rest if d["said why"] + d["saved"] != d["tried"]] + [w + ": a key saved" for w, *_, d in x if d["keys saved"] or not d["keys tried"]]
def gap():
    x = saves("r"); n = {}; [n.__setitem__((c, k), n.get((c, k), 0) + d["saved"] + d["keys saved"]) for _, k, c, d in x]
    return ", ".join(f"{c} {k} {v}" for (c, k), v in n.items()), [f"{c}, {k}: r saved none" for (c, k), v in n.items() if not v and k != "import" and (c not in PS or k.startswith("undo"))]
def same():
    x = [(f"{m} {s}, {c}", one(m, s, "same", shell=c)) for m, s, c in EACH]; k = [(f"{m} {s}, {c}: a key came back", a, one(m, s, "key back", shell=c, arm=a)) for m, s, c in EACH for a in "rv"]
    return f"{sum(d['tried'] for _, d in x)} saves; undo brought back a key in r {sum(d['saved'] for _, a, d in k if a == 'r')} and in v {sum(d['saved'] for _, a, d in k if a == 'v')} times of {sum(d['tried'] for _, a, d in k if a == 'v')}", [w for w, d in x if d["differ"] or d["wrong"] or not d["tried"]] + [w for w, a, d in k if a == "v" and (d["saved"] or d["said why"] != d["tried"] or d["tried"] != 3)]
def hooks():
    x = [(a, f"{m} {s}, {c}", c, one(m, s, "hooks", shell=c, arm=a)) for a in "rv" for m, s, c in HOOKS]; two = {m: sum(one(m, s, "hooks", shell=c, arm="r")["exit 2"] for s in SEEDS for c in SHELLS[m] if "posix" in c) for m in SHELLS if m != "windows powershell"}
    return f"{sum(d['tried'] for a, *_, d in x if a == 'v')} hooks in v, exit 2 in r in posix mode {two}", [w for a, w, c, d in x if a == "v" and (d["exit 2"] or not d["tried"] or c not in PS and d["other than 0"])] + ([] if two["windows git-bash"] else ["r never ended with 2 in Git Bash"])
def hooks_same(): x = [(f"{m} {s}, {c}", one(m, s, "hooks same", shell=c)) for m, s, c in HOOKS if c != UNIX[-1]]; return f"{sum(d['tried'] for _, d in x)} hooks", [w for w, d in x if d["differ"] or not d["tried"]]
def quick():
    said, wrong = [], []
    for m in SHELLS:
        for c in CORES[m]:
            for k in ("note", "undo of a removal", "prompt"):
                r, v = (statistics.median(one(m, s, "time", shell=c)[k][a] for s in SEEDS) for a in "rv"); said.append(f"{m} {c} {k} {r:g} and {v:g}")
                if v > r + max(.1 * r, 20) + (0 if k != "undo of a removal" else .5 * r): wrong.append(f"{m}, {c}, {k}: slower")
    return "ms: " + ", ".join(said), wrong
def checks():
    """Every job of checks.yml but the experiment's own: its log is there, ends, and has no error. docs may fail over the changelog alone."""
    s = next(p for p in Path(__file__).resolve().parents if (p / ".github").is_dir()).joinpath(".github/workflows/checks.yml").read_text(encoding="utf-8").split("\njobs:\n")[1]; names, wrong = [], []
    for job, body in re.findall(r"(?ms)^  ([\w-]+):(.*?)(?=^  [\w-]+:|\Z)", s):
        if "dev/drafts/" in body: continue      # the job of an experiment: this one, judged above, or a neighbour
        lists = [[x.strip().strip('"') for x in l.split(",")] for l in re.findall(r"(?ms)^        \w+:(?: *#[^\n]*)?\s*\[(.*?)\]", body)]; names += [f"{job} ({', '.join(c)})".replace("/", "_") for c in itertools.product(*lists)] if lists else [job]
    for n in names:
        t = LOGS.get(n, ""); bad = [x for x in re.findall(r"(?m)^\S* ?FAIL (.*)", t) if not x.startswith("changelog:")]
        if "Cleaning up orphan processes" not in t: wrong.append(n + ": no whole log")
        elif "##[error]" in t and (n != "docs" or bad or "FAIL changelog:" not in t): wrong.append(n + ": failed")
    return f"{len(names) - len(wrong)} of {len(names)} jobs", wrong
for n, f in enumerate((files, none_saved, gap, same, hooks, hooks_same, quick, checks), 1): condition(n, f)
print("FAILED: " + ", ".join(map(str, failed)) if failed else "ALL HOLD")
