"""Experiment 253: python3 judge.py <folder>. Applies the conditions of plan.md to the log files in the folder, one per job and named after it, as GitHub gives them for a whole run ("12_e253 macos-15.txt").
The jobs of checks.yml are judged too, so their logs belong in the same folder. For a trial with other seeds: SEEDS="1 2 3"."""
import collections, functools, itertools, json, os, re, statistics, sys
from pathlib import Path
SEEDS = [int(s) for s in os.environ.get("SEEDS", "8461 8462 8463").split()]; failed = []; PER = lambda job: 23 if "slow" in job else 2 if "vscode" in job else 1      # the lines the probe writes for one seed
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
SH = ["PowerShell 5.1", "PowerShell 7"]; part = lambda p, job="": [(s, line(f"e253 {job or p}", s, part=p)) for s in SEEDS]; full = lambda d: d["checks"] == d["passed"] > 0
def rule(x, *tests):
    """X: (seed, line). Each test is a name and a function; every line has to pass every one."""
    return [f"{s}: {n}" for s, d in x for n, t in tests if not t(d)]
def files():
    x = [(f"{m} {s}", next(d for d in lines(f"e253 slow {m}", s, part="files") if "files of r" in d)) for m in MACHINES for s in SEEDS]
    return f"{len(x)} runs", rule(x, ("changed", lambda d: d["changed or gone in v"] == ["hooks/win/copilot.ps1", "hooks/win/secret-guard.ps1", "hooks/win/si.ps1"]), ("new", lambda d: d["new in v"] == ["hooks/win/own.ps1"]))
def locks():
    x = part("locks"); ask = [f"the user asked, {h}" for h in SH]; hand = [f"a file changed by hand, {h}" for h in SH]; own = [f"the note command's own text, {h}" for h in SH]
    return f"{sum(d[k]['cases'] for _, d in x for k in ask + hand)} cases, {sum(d[k]['different'] for _, d in x for k in ask + hand)} different", rule(x, ("checks", full), ("asked", lambda d: all(d[k]["different"] == 0 and d[k]["refused"] > 0 and d[k]["agreed"] > 0 for k in ask)),
        ("by hand", lambda d: all(d[k]["different"] == 0 and d[k]["refused"] > 0 and d[k]["let through"] > 0 for k in hand)), ("own text", lambda d: all(d[k] == {"harmless": 4, "ways round the lock": 16, "wrong": 0} for k in own)))
def steps():
    x = part("both"); notes = [f"notes, {h}" for h in SH]; texts = [f"{t}, {h}" for t in ("made-up lines", "lines of this repo", "long texts") for h in SH]
    return f"{sum(d[k]['steps'] for _, d in x for k in notes)} steps, {sum(d[k]['texts'] for _, d in x for k in texts)} texts", rule(x, ("checks", full), ("steps", lambda d: all(d[k]["different"] == 0 and d[k]["not without the user"] > 0 and d[k]["AGENTS.md kept or named"] > 0 for k in notes)), ("texts", lambda d: all(d[k]["of them not by PowerShell"] == 0 for k in texts)))
def alone():
    x = part("alone"); ask = lambda d: [d[f"{h}: ask mode"] for h in SH]
    return f"{sum(a['changes not agreed to'] for _, d in x for a in ask(d))} changes not agreed to, {sum(a['of them written'] for _, d in x for a in ask(d))} written", rule(x, ("checks", full), ("not agreed to", lambda d: all(a["changes not agreed to"] > 0 and a["of them written"] == 0 for a in ask(d))),
        ("agreed to", lambda d: all(a["of these written"] == a["agreed to"] > 0 for a in ask(d))), ("by hand", lambda d: all(a["by hand, refused of 5"] == 5 for a in ask(d))), ("lock broken", lambda d: all(a["lock broken, refused of 4"] == 4 for a in ask(d))), ("AGENTS.md", lambda d: all(d[f"{h}: AGENTS.md, right of 4"] == 4 for h in SH)))
def app():
    x = part("app"); told, md = "told lines kept, of 4", "AGENTS.md loaded before and after the first note"
    return "told lines kept in r " + " ".join(str(d[f"r, {h}: {told}"]) for _, d in x for h in SH) + ", in v " + " ".join(str(d[f"v, {h}: {told}"]) for _, d in x for h in SH), rule(x, ("checks of v", lambda d: full(d["v, "])), ("v", lambda d: all(d[f"v, {h}: {told}"] == 4 and d[f"v, {h}: {md}"] == [True, True] for h in SH)),
        ("r", lambda d: all(d[f"r, {h}: {told}"] <= 3 and d[f"r, {h}: {md}"] == [True, False] for h in SH)))
def copilot():
    x = part("copilot"); want = {"told line without an answer, changed": False, "with one, changed": True, "by hand, refused of 3": 0, "keys refused of 2": 2, "Claude Code with a Copilot id, changed": False}
    code = [(f"{h} {s}", line(f"e253 vscode {h}", s, part="vscode", arm="v", shell=h[11:])) for h in ("powershell-7", "powershell-5.1") for s in SEEDS]
    return f"{sum(d['passed'] for _, d in x)} of {sum(d['checks'] for _, d in x)} checks, VS Code failed {sum(d['failed'] for _, d in code)} of {sum(d['of'] for _, d in code)}", rule(x, ("checks", full), ("ask mode", lambda d: all(d[f"{h}: ask mode in Copilot"] == want for h in SH))) + rule(code, ("VS Code", lambda d: d["failed"] == 0 and d["of"] > 0), ("VS Code, ask", lambda d: d["ask"] == {"without": True, "with": True, "by_hand": True}), ("VS Code, keys", lambda d: d["guard"]["denied"] == d["guard"]["of"] > 0))
def times():
    x = part("alone"); m = {f"{h}, {n}": statistics.median(d[f"{h}: {a}"][k] for _, d in x) for h in SH for n, a, k in (("guard", "ms", "guard"), ("request", "ms", "prompt"), ("refused", "ask mode", "ms by hand"))}
    return ", ".join(f"{k} {v:g} ms" for k, v in m.items()), [k for k, v in m.items() if not v < 1000]
def slow():
    got = {(a, m, s, d["by seconds"], d["way"], w["write"]): w["in the file"] for a in "rv" for m in MACHINES for s in SEEDS for d in slowed(f"e253 slow {m}", s, "ask mode", a, MACHINES[m]) for w in writes(d, "told")}; v = {k: x for k, x in got.items() if k[0] == "v" and k[3] < 30}; r = {k: x for k, x in got.items() if k[0] == "r" and 12 <= k[3] <= 22}
    assert len(got) == 20 * len(MACHINES) * len(SEEDS), f"{len(got)} writes"
    return f"told lines lost in v {sum(v.values())} of {len(v)}, in r when slowed {sum(r.values())} of {len(r)}", [k for k, x in v.items() if x is not False] + [k for k, x in r.items() if x is not True]
for n, f in enumerate((files, locks, steps, alone, app, copilot, times, slow, checks), 1): condition(n, f)
print("FAILED: " + ", ".join(map(str, failed)) if failed else "ALL HOLD")
