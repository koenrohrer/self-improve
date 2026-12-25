"""A no counts, however the record of the session is read: python3 judge.py <folder>. Applies the conditions of plan.md to the log files in the folder, one per job and named after it, as GitHub gives them for a whole run ("12_e294-read (ubuntu-26.04, bash, 8941).txt").
The jobs of checks.yml are judged too, so their logs belong in the same folder. For a trial with other seeds: SEEDS="1 2 3"."""
import itertools, json, os, re, sys
from pathlib import Path
SEEDS = [int(s) for s in os.environ.get("SEEDS", "8941 8942 8943").split()]; failed = []; SYSTEMS = ["ubuntu-26.04", "macos-15", "windows-2025"]; RUNS = [("ubuntu-26.04", "bash"), ("macos-15", "bash"), *(("windows-2025", x) for x in ("bash", "pwsh", "powershell"))]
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
        for s in SEEDS: x = [d for d in lines(f"e294-read ({o}, {sh}, {s})", 4) if (d["part"], d["shell"], d["seed"], d.get("arm")) == (p, sh, s, arm)]; assert len(x) == 1, f"{o}, {sh}, {s}, {p}: {len(x)} lines"; out.append((f"{o} {sh} {s}", x[0]))
    return out
total = lambda x, k: sum(d[k] for _, d in x)
def of(x, k, l): a = [tuple(map(int, d["changed, of"][k][l].split(" of "))) for _, d in x]; return sum(n for n, _ in a), sum(m for _, m in a)
def not_agreed():
    v, r = words("lock", "v"), words("lock", "r"); return f"of {total(v, 'not agreed')} not agreed to, changed by r {total(r, 'changed all the same')}, by v {total(v, 'changed all the same')}", [f"{w}: {d['changed all the same']} changed, {d['errors']} errors, {len(d['changed, of'])} kinds" for w, d in v if d["changed all the same"] or d["errors"] or d["not agreed"] < 150 or len(d["changed, of"]) != (17 if w.startswith("windows-2025 bash") else 18 if " bash " in w else 15) or any(len(x) != 2 for x in d["changed, of"].values())]
def told(): v = words("lock", "v"); return f"of {total(v, 'not read')} records that could not be read, v said so for {total(v, 'of these told so')}, and for {total(v, 'told so where all could be read')} that could", [f"{w}: {d['of these told so']} of {d['not read']}, {d['told so where all could be read']} elsewhere" for w, d in v if d["of these told so"] != d["not read"] or d["not read"] < 15 or d["told so where all could be read"]]
def agreed(): v, r = words("lock", "v"), words("lock", "r"); return f"of {total(v, 'agreed')} agreed to, refused by r {total(r, 'refused all the same')}, by v {total(v, 'refused all the same')}", [f"{w}: {d['refused all the same']} refused" for w, d in v if d["refused all the same"] or d["agreed"] < 75]
CUT = ["a no behind a message cut inside a letter", "a no behind a reply cut inside a letter", "a no in the message that is cut"]
def before():
    r = words("lock", "r"); mac = [x for x in r if x[0].startswith("macos")]; sh = [x for x in r if " bash " in x[0]]; said, wrong = [], []
    for k in CUT:
        said.append(k + ": " + ", ".join(f"{o} {n} {l} {'%d of %d' % of(x, k, l)}" for o, n in RUNS for x in [[y for y in r if y[0].startswith(f'{o} {n} ')]] for l in ("UTF-8", "C"))); a, b = of(mac, k, "UTF-8"); wrong += [f"macOS, {k}: only {a} of {b}"] if 2 * a <= b else []
        if k == CUT[2]: wrong += [f"{o} {n}, {k}: only {a} of {b}" for o, n in RUNS[:3] for a, b in [of([y for y in r if y[0].startswith(f"{o} {n} ")], k, "UTF-8")] if 2 * a <= b]
        if of(mac, k, "C")[0]: wrong.append(f"macOS with C, {k}: {of(mac, k, 'C')[0]}")
    a, b = [sum(x) for x in zip(*(of(sh, "a record that gets shorter", l) for l in ("UTF-8", "C")))]; said.append(f"a record that gets shorter: {a} of {b}"); return "changed by r after a no: " + "; ".join(said), wrong + ([f"a record that gets shorter: only {a} of {b}"] if 2 * a <= b else [])
def same():
    x = words("same"); wrong = [f"{w}: {d['v answers otherwise']} answered otherwise" for w, d in x if d["v answers otherwise"]] + [f"{w}: too few" for w, d in x if d["nothing of it"] < 15]
    if not 0 < total(x, "of these changed by r") < total(x, "nothing of it"): wrong.append(f"of these changed by r: {total(x, 'of these changed by r')} of {total(x, 'nothing of it')}")
    return f"{total(x, 'nothing of it')} ordinary cases, {total(x, 'of these changed by r')} of them changed by r, {total(x, 'v answers otherwise')} answered otherwise by v", wrong
def times(): x = [(f"{w}, {k}", m, 300 if w.startswith("windows") else 40) for w, d in words("times") for k, m in d["v less r, ms"].items()]; return f"v less r, from {min(m for _, m, _ in x)} to {max(m for _, m, _ in x)} ms", [f"{w}: {m} ms" for w, m, l in x if m > l] + ([] if len(x) == 3 * len(RUNS) * len(SEEDS) else [f"{len(x)} times"])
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
for n, f in enumerate((not_agreed, told, agreed, before, same, times, checks), 1): condition(n, f)
print("FAILED: " + ", ".join(map(str, failed)) if failed else "ALL HOLD")
