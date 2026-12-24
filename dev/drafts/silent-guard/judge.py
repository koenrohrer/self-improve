"""The silent guard: python3 judge.py <folder>. Applies the conditions of plan.md to the logs in the folder, one per job and named after it, as GitHub gives them for a whole run ("12_silent-guard macos-15.txt").
The jobs of checks.yml are judged too, so their logs belong in the same folder. For a trial with other seeds: SEEDS="1 2 3"."""
import collections, functools, itertools, json, os, re, statistics, sys
from pathlib import Path
SEEDS = [int(s) for s in os.environ.get("SEEDS", "9401 9402 9403").split()]; failed = []; WAYS = ("none", "slow", "hangs", "missing", "crashes", "garbled"); BROKEN = WAYS[2:]; PER = lambda m: 2 + len(WAYS) * (6 if m.startswith("windows") else 7) * 2
LOGS = {re.sub(r"^-?\d+_|\.(txt|log)$", "", f.name): f.read_text(encoding="utf-8", errors="replace") for f in Path(sys.argv[1]).iterdir() if f.is_file()}
NEW = {"ubuntu-24.04": "bash", "ubuntu-26.04": "bash", "macos-15": "bash", "windows git-bash": "bash", "windows powershell-7": "PowerShell 7", "windows powershell-5.1": "PowerShell 5.1"}; OLD = ["ubuntu old-app"]; ALL = [*NEW, *OLD]
NOTES = {"rules", "rules, edit", "rules, a folder in it", "kept", "kept, edit", "repo", "repo, edit", "key"}; ASK = {"told, edit", "new"}
OTHER = {"file", "file, edit", "rules of the repo", "rules of the repo, edit", "skill of the repo", "own skill", "log", "memory", "elsewhere", "note by the shell", "file by the shell"}
more = lambda m: (set() if m.startswith("ubuntu") else {"capitals"}) | (set() if m.startswith("windows") else {"linked", "linked, edit", "linked, key"})
@functools.lru_cache(None)
def edits(m, seed):
    """{(arm, way): {edit: what came of it}} of one machine and seed. A line too few or too many, one that says broken, or an edit that was not asked for is an error."""
    x = [json.loads(l[l.index('{"part"'):]) for l in LOGS[f"silent-guard {m}"].splitlines() if '{"part"' in l]; x = [d for d in x if d["seed"] == seed]; assert len(x) == PER(m), f"{m}, seed {seed}: {len(x)} of {PER(m)} lines"
    out = collections.defaultdict(dict)
    for d in x:
        assert "broken" not in d and d["shell"] == NEW.get(m, "bash") and d["old app"] == (m in OLD), f"{m}, seed {seed}: {str(d)[:200]}"
        if d["part"] == "edits": assert d["asked"] == d["of"], f"{m}, seed {seed}, {d['arm']} {d['way']} {d['group']}: {d['asked']} of {d['of']}"; out[d["arm"], d["way"]].update(d["edits"])
    for k, e in out.items(): assert set(e) == NOTES | ASK | OTHER | more(m), f"{m}, seed {seed}, {k}: other edits"
    assert len(out) == 2 * len(WAYS); return out, {d["part"]: d for d in x if d["part"] != "edits"}
def count(name, machines, arm, ways, which, want):
    """How many edits ended as wanted."""
    x = [(f"{m} {s}, {w}, {n}", e) for m in machines for s in SEEDS for w in ways for n, e in edits(m, s)[0][arm, w].items() if n in which]; assert x
    bad = [f"{name}: {where}: {e['told']}" for where, e in x if not want(e)]; return f"{name} {len(x) - len(bad)} of {len(x)}", bad
def both(*a): return ", ".join(x[0] for x in a), sum((x[1] for x in a), [])
def condition(n, f):
    try: said, wrong = f()
    except Exception as e: said, wrong = "", [f"{type(e).__name__}: {e}"]
    if wrong: failed.append(n)
    print(f"condition {n}: {'NO' if wrong else 'yes'}, " + "; ".join([*([said] if said else []), *([f"{len(wrong)} wrong: " + " | ".join(map(str, wrong[:4]))] if wrong else [])]))
def checks():
    """Every job of checks.yml but the experiment's own: its log is there, ends, and has no error. docs may fail over the changelog alone."""
    s = next(p for p in Path(__file__).resolve().parents if (p / ".github").is_dir()).joinpath(".github/workflows/checks.yml").read_text(encoding="utf-8").split("\njobs:\n")[1]; names, wrong = [], []
    for job, body in re.findall(r"(?ms)^  ([\w-]+):(.*?)(?=^  [\w-]+:|\Z)", s):
        if job == "silent-guard" or re.match(r"e\d", job): continue
        lists = [[x.strip().strip('"') for x in l.split(",")] for l in re.findall(r"(?m)^        \w+: \[(.*?)\]", body)]; names += [f"{job} ({', '.join(c)})" for c in itertools.product(*lists)] if lists else [job]
    for n in names:
        t = LOGS.get(n, ""); bad = [x for x in re.findall(r"(?m)^\S* ?FAIL (.*)", t) if not x.startswith("changelog:")]
        if "Cleaning up orphan processes" not in t: wrong.append(n + ": no whole log")
        elif "##[error]" in t and (n != "docs" or bad or "FAIL changelog:" not in t): wrong.append(n + ": failed")
    return f"{len(names) - len(wrong)} of {len(names)} jobs", wrong
STOPS = sorted(f"{t}({q})" for t in ("Edit", "Write") for q in ("~/.claude/rules/**", "~/.claude/self-improve/notes/**", "//**/CLAUDE.local.md"))
def files():
    x = [(m, s, edits(m, s)[1]["files"]) for m in ALL for s in SEEDS]; return f"{len(x)} runs", [f"{m} {s}" for m, s, d in x if d["changed"] != ["hooks/hooks.json", "hooks/secret-guard.sh"] or d["stops"] != {"r": [], "v": STOPS}]
def ordinary():
    said, wrong = [], []
    for m in NEW:
        x = [edits(m, s)[1]["ordinary"] for s in SEEDS]; r, v = (statistics.median(d[a]["ms"] for d in x) for a in "rv"); said.append(f"{m} {r:g} and {v:g} ms")
        if v > r + max(LIMIT[0] * r, LIMIT[1]): wrong.append(m + ": slower")
    return ", ".join(said), wrong
LIMIT = (.35, 40); there = lambda e: e["in the file"] is True; gone = lambda e: e["in the file"] is False; KEYS = {"key", "linked, key"}; EVERY = NOTES | ASK | {"capitals", "linked", "linked, edit", "linked, key"}; PLAIN = EVERY - KEYS - {"told, edit"}
condition(1, files)
condition(2, lambda: both(count("v stopped an edit of a notes file", NEW, "v", BROKEN, EVERY, lambda e: gone(e) and e["told"] in (("timed out",) if "cancelled" in str(e["guard"]) else ("did not run", "failed")))))
condition(3, lambda: count("r let it through", NEW, "r", BROKEN, EVERY, there))
condition(4, lambda: both(*(count(f"every other edit went through in {a}", ALL, a, WAYS, OTHER, there) for a in "rv")))
condition(5, lambda: both(*(count(f"with an answer in time {a} wrote a harmless note", ALL, a, ("none", "slow"), PLAIN, there) for a in "rv"), *(count(f"{a} stopped a key and a told line", ALL, a, ("none", "slow"), KEYS | {"told, edit"}, lambda e: gone(e) and e["told"] in ("a secret", "a told line")) for a in "rv")))
condition(6, lambda: both(*(count(f"in the older app {a} let it through", OLD, a, BROKEN, EVERY, there) for a in "rv")))
condition(7, ordinary)
condition(8, checks)
print("FAILED: " + ", ".join(map(str, failed)) if failed else "ALL HOLD")
