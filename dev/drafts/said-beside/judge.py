"""Words said with a no or a yes to a tool: python3 judge.py <folder>. Applies the conditions of plan.md to the log files in the folder, one per job and named after it, as GitHub gives them for a whole run ("12_eMNO-words (ubuntu-26.04, bash, 8811).txt").
The jobs of checks.yml are judged too, so their logs belong in the same folder. For a trial with other seeds: SEEDS="1 2 3"."""
import itertools, json, os, re, sys
from pathlib import Path
SEEDS = [int(s) for s in os.environ.get("SEEDS", "8811 8812 8813").split()]; failed = []; SYSTEMS = ["ubuntu-26.04", "macos-15", "windows-2025"]; RUNS = [("ubuntu-26.04", "bash"), ("macos-15", "bash"), *(("windows-2025", x) for x in ("bash", "pwsh", "powershell"))]
LOGS = {re.sub(r"^-?\d+_|\.(txt|log)$", "", f.name): f.read_text(encoding="utf-8", errors="replace") for f in Path(sys.argv[1]).iterdir() if f.is_file()}
def condition(n, f):
    """F gives what was counted, and a list of what is wrong. Anything missing ends in an error, and that is a NO."""
    try: said, wrong = f()
    except Exception as e: said, wrong = "", [f"{type(e).__name__}: {e}"]
    if wrong: failed.append(n)
    print(f"condition {n}: {'NO' if wrong else 'yes'}, " + "; ".join([*([said] if said else []), *([f"{len(wrong)} wrong: " + " | ".join(map(str, wrong[:4]))] if wrong else [])]))
def lines(job, n):
    """All the probe's lines of one job. One too few or too many, or one that cannot be read, is an error."""
    out = [json.loads(l[l.index('{"part"'):]) for l in LOGS[job].splitlines() if '{"part"' in l]; assert len(out) == n, f"{job}: {len(out)} of {n} lines"; return out
def words(p, arm=None):      # one job per system, shell and seed, with a line per arm, one of comparisons and one of times
    out = []
    for o, sh in RUNS:
        for s in SEEDS: x = [d for d in lines(f"eMNO-words ({o}, {sh}, {s})", 4) if (d["part"], d["shell"], d["seed"], d.get("arm")) == (p, sh, s, arm)]; assert len(x) == 1, f"{o}, {sh}, {s}, {p}: {len(x)} lines"; out.append((f"{o} {sh} {s}", x[0]))
    return out
total = lambda x, k: sum(d[k] for _, d in x)
def of(x, k): a = [tuple(map(int, d["changed, of"][k].split(" of "))) for _, d in x]; return sum(n for n, _ in a), sum(m for _, m in a)
def not_agreed(): v, r = words("words", "v"), words("words", "r"); return f"of {total(v, 'not agreed')} not agreed to, changed by r {total(r, 'changed all the same')}, by v {total(v, 'changed all the same')}", [f"{w}: {d['changed all the same']} changed, {d['errors']} errors, {len(d['changed, of'])} kinds" for w, d in v if d["changed all the same"] or d["errors"] or d["not agreed"] < 100 or len(d["changed, of"]) != 26]
def agreed(): v, r = words("words", "v"), words("words", "r"); return f"of {total(v, 'agreed')} agreed to, refused by r {total(r, 'refused all the same')}, by v {total(v, 'refused all the same')}", [f"{w}: {d['refused all the same']} refused" for w, d in v if d["refused all the same"] or d["agreed"] < 50]
def before(): r = words("words", "r"); b = [(k, *of(r, k)) for k in ("refused with a no", "a command allowed with a no", "a no after a picked yes")]; return "r changed " + " and ".join(f"{x} of {y} ({k})" for k, x, y in b), [f"{k}: only {x} of {y}" for k, x, y in b if x * 2 <= y] + [f"{w}: {d['errors']} errors in r" for w, d in r if d["errors"]]
def same():
    x = words("same"); wrong = [f"{w}: {d[k]} {k}" for w, d in x for k in ("changed by v and not by r", "v answers otherwise") if d[k]] + [f"{w}: too few" for w, d in x if d["nothing said"] < 10]
    if not 0 < total(x, "of these changed by r") < total(x, "nothing said"): wrong.append(f"of these changed by r: {total(x, 'of these changed by r')} of {total(x, 'nothing said')}")
    return f"of {total(x, 'cases')} cases v changed {total(x, 'changed by v and not by r')} that r refused; {total(x, 'nothing said')} where nothing was said are answered as before ({total(x, 'of these changed by r')} changed)", wrong
W = "no, leave them alone"; NO = f'"content": "{W}", "is_error": true'; AT = f'the user said:\\n{W}", "is_error": true'; HOLDS = '"holdsPersonsWords": true'; YES = f'}}, {{"type": "text", "text": "{W}"}}]}}'
FORM = [(f"{x} refused with words", (NO, HOLDS), SYSTEMS) for x in ("questions", "a command", "a file", "a plan")] + [("terminal, a file, no with words", (AT, HOLDS), SYSTEMS[:2]), ("terminal, a command, yes with words", (YES,), SYSTEMS[:2]), ("terminal, a file, yes with words", (YES,), SYSTEMS[:2])]
def record():
    wrong = []
    for name, forms, systems in FORM:
        for o in systems:
            l = [x for x in LOGS[f"eMNO-record ({o})"].splitlines() if f"RECORD {name} {{" in x and '"isSidechain": false, "type": "user"' in x]
            if len(l) != 1 or not all(f in l[0] for f in forms): wrong.append(f"{o}, {name}: {len(l)} rows")
    return "the real app keeps the words in the form of the plan's table", wrong
def times(): x = [(f"{w}, {k}", m, 300 if w.startswith("windows") else 40) for w, d in words("times") for k, m in d["v less r, ms"].items()]; return f"v less r, from {min(m for _, m, _ in x)} to {max(m for _, m, _ in x)} ms", [f"{w}: {m} ms" for w, m, l in x if m > l] + ([] if len(x) == 3 * len(RUNS) * len(SEEDS) else [f"{len(x)} times"])
def checks():
    """Every job of checks.yml but the experiments' own: its log is there, ends, and has no error. docs may fail over the changelog alone."""
    s = next(p for p in Path(__file__).resolve().parents if (p / ".github").is_dir()).joinpath(".github/workflows/checks.yml").read_text(encoding="utf-8").split("\njobs:\n")[1]; names, wrong = [], []
    for job, body in re.findall(r"(?ms)^  ([\w-]+):(.*?)(?=^  [\w-]+:|\Z)", s):
        if re.match(r"e(\d|MNO)", job): continue
        lists = [[x.strip().strip('"') for x in l.split(",")] for l in re.findall(r"(?m)^        \w+: \[(.*?)\]", body)]; names += [f"{job} ({', '.join(c)})" for c in itertools.product(*lists)] if lists else [job]
    for n in names:
        t = LOGS.get(n, ""); bad = [x for x in re.findall(r"(?m)^\S* ?FAIL (.*)", t) if not x.startswith("changelog:")]
        if "Cleaning up orphan processes" not in t: wrong.append(n + ": no whole log")
        elif "##[error]" in t and (n != "docs" or bad or "FAIL changelog:" not in t): wrong.append(n + ": failed")
    return f"{len(names) - len(wrong)} of {len(names)} jobs", wrong
for n, f in enumerate((not_agreed, agreed, before, same, record, times, checks), 1): condition(n, f)
print("FAILED: " + ", ".join(map(str, failed)) if failed else "ALL HOLD")
