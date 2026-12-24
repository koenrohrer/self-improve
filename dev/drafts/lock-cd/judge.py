"""Item 53, a save from a folder with any letter: python3 judge.py <folder>. Applies the conditions of plan.md to the log files in the folder, one per job and named after it, as GitHub gives them for a whole run ("12_e53-probe (ubuntu-26.04, 8711).txt").
The jobs of checks.yml are judged too, so their logs belong in the same folder. For a trial with other seeds: SEEDS="1 2 3"."""
import collections, itertools, json, os, re, sys
from pathlib import Path
SEEDS = [int(s) for s in os.environ.get("SEEDS", "8714 8715 8716").split()]; failed = []; SYSTEMS = ["ubuntu-26.04", "macos-15", "windows-2025"]
LOGS = {re.sub(r"^-?\d+_|\.(txt|log)$", "", f.name): f.read_text(encoding="utf-8", errors="replace") for f in Path(sys.argv[1]).iterdir() if f.is_file()}
def lines(job, n):
    """All the probe's lines of one job. One too few or too many, or one that cannot be read, is an error."""
    out = [json.loads(l[l.index('{"part"'):]) for l in LOGS[job].splitlines() if '{"part"' in l]; assert len(out) == n, f"{job}: {len(out)} of {n} lines"; return out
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
def probe():      # five lines (control, harmless, losing, mixed, times) per shell and language: bash with none and C.UTF-8, on Windows PowerShell 7 and 5.1 too
    out = []
    for o in SYSTEMS:
        for s in SEEDS:
            x = lines(f"e274-probe ({o}, {s})", 20 if o.startswith("windows") else 10); want = [("bash", "none"), ("bash", "C.UTF-8")] + ([("pwsh", "none"), ("powershell", "none")] if o.startswith("windows") else [])
            for sh, l in want:
                for p in ("control", "harmless", "losing", "mixed", "times"): y = [d for d in x if (d["part"], d["shell"], d["language"], d["seed"]) == (p, sh, l, s)]; assert len(y) == 1, f"{o}, {s}, {sh}, {l}, {p}: {len(y)} lines"; out.append((f"{o} {s} {sh} {l}", y[0]))
    return out
part = lambda p: [(w, d) for w, d in probe() if d["part"] == p]; total = lambda x, k: sum(d[k] for _, d in x)
def harmless():
    x = part("harmless"); return f"of {total(x, 'cases')} harmless saves refused by r {total(x, 'refused by r')}, by v {total(x, 'refused by v')}", [f"{w}: {d['refused by v']} refused by v, {d['errors']} errors, {d['refused by r']} refused by r" for w, d in x if d["refused by v"] or d["errors"] or not d["refused by r"] or d["cases"] < 80]
OLD_GAP = re.compile(r": (a name|cp|rm, wildcard), in backticks there$")      # a file name right before the closing backtick: not seen by r either, nor behind a plain folder
def losing():
    x = part("losing"); return f"of {total(x, 'cases')} losing commands refused by r {total(x, 'refused by r')}, by v {total(x, 'refused by v')}", [f"{w}: {d['pass v, not r']} pass v and not r, {d['errors']} errors" for w, d in x if d["pass v, not r"] or d["errors"] or d["refused by v"] < d["refused by r"] or d["cases"] < 100] + [f"{w}, not refused: {k}" for w, d in x for k in d["not refused by v, which"] if not OLD_GAP.search(k)]
def run():
    x = part("mixed") + part("harmless"); c = part("control"); n = sum(d["pass v, not r"] * len(d["of these run by"]) for _, d in x)
    return f"{total(part('mixed'), 'cases')} mixed; {n} runs of what passes v and not r; control: {total(c, 'seen to lose')} of {total(c, 'run')} seen to lose", [f"{w}: {d['of these lost something'][:2]}, {d['errors']} errors" for w, d in x if d["of these lost something"] or d["errors"]] + [f"{w}: control {d['seen to lose']} of {d['run']}" for w, d in c if d["seen to lose"] != d["run"] or not d["run"]] + [f"{w}: nothing new passes" for w, d in part("mixed") if not d["pass v, not r"] and d["shell"] == "bash"]
APP = ["ubuntu-26.04", "macos-15", "windows git-bash", "windows powershell-7", "windows powershell-5.1"]
def old():
    x = [(f"{o} {s}", d) for o in SYSTEMS for s in SEEDS for d in lines(f"e274-old ({o}, {s})", 3)] + [(m, d) for m in APP for d in lines(f"e274-app {m}", 1)]; least = {"235": 1000, "242": 500, "263": 5000, "258": 40}
    return f"{total(x, 'calls')} calls of 235, 242, 258 and 263, {sum(sum(d['different'].values()) for _, d in x)} answered differently", [f"{w}, {d['probe']}: {k} {n}" for w, d in x for k, n in d["different"].items() if d["probe"] != "263" or not k.startswith("r:refused v: cd /srv/W && bash si.sh note other --ok <<")] + [f"{w}, {d['probe']}: {d['calls']} calls" for w, d in x if d["calls"] < least[d["probe"]] or d["calls"] != d["same, refused"] + d["same, passed"] + sum(d["different"].values())] + [f"263 on {o}: {n} different, not 80" for o, n in ((w, sum(d["different"].values())) for w, d in x if d["probe"] == "263") if n != 80]
def times():
    x = [(w, k, m, 30 if d["shell"] != "bash" else 5) for w, d in part("times") for k, m in d["v less r, ms"].items() if k != "a save from such a folder"]; return f"v less r at most {max(m for _, _, m, l in x if l == 5)} ms in bash, {max(m for _, _, m, l in x if l == 30)} in PowerShell", [f"{w}, {k}: {m} ms" for w, k, m, l in x if m > l]
for n, f in enumerate((harmless, losing, run, old, times, checks), 1): condition(n, f)
print("FAILED: " + ", ".join(map(str, failed)) if failed else "ALL HOLD")
