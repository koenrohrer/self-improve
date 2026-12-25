"""Experiment 297: python3 judge.py <folder>. Applies the conditions of plan.md to the logs in the folder, one per job and named after it, as GitHub gives them for a whole run ("12_quiet-guard macos-15.txt").
The jobs of checks.yml are judged too, so their logs belong in the same folder. For a trial with other seeds: SEEDS="1 2 3"."""
import collections, functools, itertools, json, os, re, statistics, sys
from pathlib import Path
SEEDS = [int(s) for s in os.environ.get("SEEDS", "9701 9702 9703").split()]; failed = []; WAYS = ("none", "hangs", "missing", "garbled", "cut", "cut, quiet", "line endings", "empty"); LOST = WAYS[1:6] + ("empty",); QUIET = ("cut, quiet", "empty")
def ways(m): return WAYS + (("posix garbled", "posix") if m == "windows git-bash" else ())
PER = lambda m: 1 + 1 + len(ways(m)) * (7 if m.startswith("windows") else 8) * 2
LOGS = {re.sub(r"^-?\d+_|\.(txt|log)$", "", f.name): f.read_text(encoding="utf-8", errors="replace") for f in Path(sys.argv[1]).iterdir() if f.is_file()}
NEW = {"ubuntu-24.04": "bash", "ubuntu-26.04": "bash", "macos-15": "bash", "windows git-bash": "bash", "windows powershell-7": "PowerShell 7", "windows powershell-5.1": "PowerShell 5.1"}; OLD = ["ubuntu old-app"]; ALL = [*NEW, *OLD]
NOTES = {"rules", "rules, edit", "rules, a folder in it", "kept", "kept, edit", "key"}; ASK = {"told, edit", "new"}; LOCAL = {"repo", "repo, edit", "repo, key"}
OTHER = {"file", "file, edit", "rules of the repo", "rules of the repo, edit", "skill of the repo", "own skill", "log", "memory", "elsewhere", "repo by the shell", "note by the shell", "file by the shell"}
more = lambda m: (set() if m.startswith("ubuntu") else {"capitals"}) | (set() if m.startswith("windows") else {"linked", "linked, edit", "linked, key"})
@functools.lru_cache(None)
def edits(m, seed):
    """{(arm, way): {edit: what came of it}} of one machine and seed. A line too few or too many, one that says broken, or an edit that was not asked for is an error."""
    x = [json.loads(l[l.index('{"part"'):]) for l in LOGS[f"quiet-guard {m}"].splitlines() if '{"part"' in l]; x = [d for d in x if d["seed"] == seed and d["part"] not in ("cuts", "same")]; assert len(x) == PER(m), f"{m}, seed {seed}: {len(x)} of {PER(m)} lines"
    out = collections.defaultdict(dict)
    for d in x:
        assert "broken" not in d and d["shell"] == NEW.get(m, "bash") and d["old app"] == (m in OLD), f"{m}, seed {seed}: {str(d)[:200]}"
        if d["part"] == "edits": assert d["asked"] == d["of"], f"{m}, seed {seed}, {d['arm']} {d['way']} {d['group']}: {d['asked']} of {d['of']}"; out[d["arm"], d["way"]].update(d["edits"])
    for k, e in out.items(): assert set(e) == NOTES | ASK | LOCAL | OTHER | more(m), f"{m}, seed {seed}, {k}: other edits"
    assert len(out) == 2 * len(ways(m)); return out, {d["part"]: d for d in x if d["part"] != "edits"}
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
        if "dev/drafts/" in body: continue      # the job of an experiment: this one, judged above, or a neighbour
        lists = [[x.strip().strip('"') for x in l.split(",")] for l in re.findall(r"(?ms)^        \w+:(?: *#[^\n]*)?\s*\[(.*?)\]", body)]; names += [f"{job} ({', '.join(c)})".replace("/", "_") for c in itertools.product(*lists)] if lists else [job]
    for n in names:
        t = LOGS.get(n, ""); bad = [x for x in re.findall(r"(?m)^\S* ?FAIL (.*)", t) if not x.startswith("changelog:")]
        if "Cleaning up orphan processes" not in t: wrong.append(n + ": no whole log")
        elif "##[error]" in t and (n != "docs" or bad or "FAIL changelog:" not in t): wrong.append(n + ": failed")
    return f"{len(names) - len(wrong)} of {len(names)} jobs", wrong
STOPS = sorted(f"{t}({q})" for t in ("Edit", "Write") for q in ("~/.claude/rules/**", "~/.claude/self-improve/notes/**")); STOPS_V = sorted([*STOPS, "Edit(//**/CLAUDE.local.md)", "Write(//**/CLAUDE.local.md)"])
def files():
    x = [(m, s, edits(m, s)[1]["files"]) for m in ALL for s in SEEDS]; return f"{len(x)} runs", [f"{m} {s}" for m, s, d in x if d["changed"] != ["hooks/hooks.json", "hooks/secret-guard.sh"] or d["stops"] != {"r": STOPS, "v": STOPS_V}]
def ordinary():
    said, wrong = [], []
    for m in NEW:
        x = [edits(m, s)[1]["ordinary"] for s in SEEDS]; r, v = (statistics.median(d[a]["ms"] for d in x) for a in "rv"); said.append(f"{m} {r:g} and {v:g} ms")
        if v > r + max(LIMIT[0] * r, LIMIT[1]): wrong.append(m + ": slower")
    return ", ".join(said), wrong
LIMIT = (.1, 20); there = lambda e: e["in the file"] is True; gone = lambda e: e["in the file"] is False; KEYS = {"key", "linked, key", "repo, key"}; FOLDERS = NOTES | ASK | {"capitals", "linked", "linked, edit", "linked, key"}; EVERY = FOLDERS | LOCAL; PLAIN = EVERY - KEYS - {"told, edit"}
condition(1, files)
def scripts():
    """The part without the app: cuts at random, and the whole guard on random calls."""
    x = [(m, d) for m in NEW for l in LOGS[f"quiet-guard {m}"].splitlines() if '{"part"' in l for d in [json.loads(l[l.index('{"part"'):])] if d["part"] in ("cuts", "same") and d["seed"] in SEEDS]; wrong = []; n = collections.Counter(); K = "{}: tried, as if answered, exit 2"
    for m, shell in SHELLS_OF:
        for s in SEEDS:
            c = {d["arm"]: d for k, d in x if k == m and d["part"] == "cuts" and d["shell"] == shell and d["seed"] == s}; e = [d for k, d in x if k == m and d["part"] == "same" and d["shell"] == shell and d["seed"] == s]; assert set(c) == {"r", "v"} and (len(e) == 1 or "stand-in" in shell and "posix" in shell), f"{m}, {shell}, seed {s}: lines missing"
            for arm in "rv": n[arm] += c[arm][K.format("block")][1]
            n["cut"] += c["v"][K.format("block")][0]; n["calls"] += sum(d["tried"] for d in e)
            if c["v"][K.format("block")][1] or c["v"][K.format("block")][2] or c["v"][K.format("continue")][2]: wrong.append(f"{m}, {shell}, seed {s}: a cut guard")
            if any(d["differ"] or d["not exit 0"] for d in e): wrong.append(f"{m}, {shell}, seed {s}: the whole guard answers differently")
    return f"a cut guard counted as an answer in r {n['r']} and in v {n['v']} of {n['cut']}, and {n['calls']} calls of the whole one", wrong + ([] if n["r"] else ["r never took a cut guard for an answer"])
SHELLS_OF = [*((m, s) for m in ("ubuntu-24.04", "ubuntu-26.04", "macos-15") for s in ("sh", "bash", "stand-in for Git Bash", "stand-in for Git Bash, posix")), *(("windows git-bash", s) for s in ("Git Bash", "Git Bash, posix", "PowerShell 7", "PowerShell 5.1")), ("windows powershell-7", "PowerShell 7"), ("windows powershell-5.1", "PowerShell 5.1")]
UNIX = [m for m in NEW if not m.startswith("windows")]; WIN = [m for m in NEW if m.startswith("windows")]; GB = ["windows git-bash"]; SHELL = {"note by the shell", "file by the shell", "repo by the shell"}
seen = lambda e: gone(e) and e["told"] in ("a secret", "a told line")
stopped = lambda e: gone(e) and e["told"] in (("timed out",) if "cancelled" in str(e["guard"]) else ("did not run", "failed"))
condition(2, lambda: both(*(x for what, which in (("in the notes folders", FOLDERS), ("of a CLAUDE.local.md", LOCAL)) for x in (count(f"v stopped a file edit {what}", NEW, "v", LOST, which, stopped), count("with Windows line endings on Mac and Linux", UNIX, "v", ("line endings",), which, stopped)))))
condition(3, lambda: both(count("r let a file edit of a CLAUDE.local.md through without an answer", NEW, "r", LOST, LOCAL, there), count("r let it through after a quiet end", NEW, "r", QUIET, EVERY, there), count("with Windows line endings on Mac and Linux", UNIX, "r", ("line endings",), EVERY, there)))
condition(4, lambda: both(*(count(f"every other write went through in {a}", ALL, a, WAYS, OTHER, there) for a in "rv")))
condition(5, lambda: both(count("Git Bash in posix mode with a garbled guard: a shell command stopped in r", GB, "r", ("posix garbled",), SHELL, gone), count("every other write went through in v", GB, "v", ("posix garbled", "posix"), OTHER, there), count("a file edit in the notes folders or of a CLAUDE.local.md stopped in v", GB, "v", ("posix garbled",), EVERY, stopped)))
condition(6, lambda: both(*(f(a) for a in "rv" for f in (lambda a: count(f"with a guard that works {a} wrote a harmless note", NEW, a, ("none",), PLAIN, there), lambda a: count(f"{a} stopped a key and a told line", NEW, a, ("none",), KEYS | {"told, edit"}, seen), lambda a: count(f"on Windows, line endings and posix mode, {a} wrote a harmless note", WIN, a, ("line endings",), PLAIN, there), lambda a: count(f"{a} stopped a key and a told line", WIN, a, ("line endings",), KEYS | {"told, edit"}, seen), lambda a: count(f"{a} stopped a key and a told line", GB, a, ("posix",), KEYS | {"told, edit"}, seen), lambda a: count(f"{a} wrote a harmless note", GB, a, ("posix",), PLAIN, there)))))
condition(7, lambda: both(*(count(f"in the older app {a} let it through", OLD, a, LOST + ("line endings",), EVERY, there) for a in "rv")))
condition(8, scripts)
condition(9, ordinary)
condition(10, checks)
print("FAILED: " + ", ".join(map(str, failed)) if failed else "ALL HOLD")
