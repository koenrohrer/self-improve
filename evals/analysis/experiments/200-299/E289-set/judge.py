"""Only the user's own messages and replies count: python3 judge.py <folder>. Applies the conditions of plan.md to the log files in the folder, one per job and named after it, as GitHub gives them for a whole run ("12_e289-lock (ubuntu-26.04, bash, 8891).txt").
The jobs of checks.yml are judged too, so their logs belong in the same folder. For a trial with other seeds: SEEDS="1 2 3"."""
import itertools, json, os, re, sys
from pathlib import Path
SEEDS = [int(s) for s in os.environ.get("SEEDS", "8891 8892 8893").split()]; failed = []; SYSTEMS = ["ubuntu-26.04", "macos-15", "windows-2025"]; RUNS = [("ubuntu-26.04", "bash"), ("macos-15", "bash"), *(("windows-2025", x) for x in ("bash", "pwsh", "powershell"))]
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
def words(p, arm=None):      # one job per system, shell and seed, with a line per arm, one of comparisons, one of the prompt hook and one of times
    out = []
    for o, sh in RUNS:
        for s in SEEDS: x = [d for d in lines(f"e289-lock ({o}, {sh}, {s})", 5) if (d["part"], d["shell"], d["seed"], d.get("arm")) == (p, sh, s, arm)]; assert len(x) == 1, f"{o}, {sh}, {s}, {p}: {len(x)} lines"; out.append((f"{o} {sh} {s}", x[0]))
    return out
total = lambda x, k: sum(d[k] for _, d in x)
def of(x, k): a = [tuple(map(int, d["changed, of"][k].split(" of "))) for _, d in x]; return sum(n for n, _ in a), sum(m for _, m in a)
def not_agreed(): v, r = words("lock", "v"), words("lock", "r"); return f"of {total(v, 'not agreed')} not agreed to, changed by r {total(r, 'changed all the same')}, by v {total(v, 'changed all the same')}", [f"{w}: {d['changed all the same']} changed, {d['errors']} errors, {len(d['changed, of'])} kinds" for w, d in v if d["changed all the same"] or d["errors"] or d["not agreed"] < 100 or len(d["changed, of"]) != 21]
def agreed(): v, r = words("lock", "v"), words("lock", "r"); return f"of {total(v, 'agreed')} agreed to, refused by r {total(r, 'refused all the same')}, by v {total(v, 'refused all the same')}", [f"{w}: {d['refused all the same']} refused" for w, d in v if d["refused all the same"] or d["agreed"] < 50]
CONTROL = [("a request in one, in parts", 4), ("a yes in one that was sent", 10), ('a yes to a question called "response"', 2), ("a no as the own reply beside a yes to it", 2), ("answers that cannot be read, after a yes", 4)]      # r lets more than one in so many through
def before():
    r = words("lock", "r"); b = [(k, *of(r, k), n) for k, n in CONTROL]; hid = of(r, "a yes, then one that was sent")
    return "r changed " + ", ".join(f"{x} of {y} ({k})" for k, x, y, _ in b) + f"; it refused {hid[1] - hid[0]} of {hid[1]} agreed ones, over a message sent after the yes", [f"{k}: only {x} of {y}" for k, x, y, n in b if x * n <= y] + ([f"refused only {hid[1] - hid[0]} of {hid[1]}"] if hid[0] * 2 >= hid[1] else []) + [f"{w}: {d['errors']} errors in r" for w, d in r if d["errors"]]
def same():
    x = words("same"); wrong = [f"{w}: {d['v answers otherwise']} answered otherwise" for w, d in x if d["v answers otherwise"]] + [f"{w}: too few" for w, d in x if d["nothing of it"] < 10]
    if not 0 < total(x, "of these changed by r") < total(x, "nothing of it"): wrong.append(f"of these changed by r: {total(x, 'of these changed by r')} of {total(x, 'nothing of it')}")
    return f"{total(x, 'nothing of it')} ordinary cases, {total(x, 'of these changed by r')} of them changed by r, {total(x, 'v answers otherwise')} answered otherwise by v", wrong
AG = "from another session's agent"
def hook():
    x = words("hook"); wrong = [f"{w}: {d[k]} {k}" for w, d in x for k in ("errors", "of these answered by v", "v answers otherwise") if d[k]] + [f"{w}: too few" for w, d in x if d["sent"] < 40 or d["own"] < 20 or d["from another session's agent"] < 10]
    wrong += [f"{w}: r answered {d['of those answered by r']} of {d[AG]} of an agent, {d['of these answered by r']} of {d['own']} of the user" for w, d in x if d["of those answered by r"] != d["from another session's agent"] or d["of these answered by r"] != d["own"]]
    return f"of {total(x, 'sent')} messages that were sent v answered {total(x, 'of these answered by v')}; r answered {total(x, 'of those answered by r')} of {total(x, AG)} from another session's agent; {total(x, 'own')} of the user's, {total(x, 'v answers otherwise')} answered otherwise by v", wrong
def times(): x = [(f"{w}, {k}", m, 300 if w.startswith("windows") else 40) for w, d in words("times") for k, m in d["v less r, ms"].items()]; return f"v less r, from {min(m for _, m, _ in x)} to {max(m for _, m, _ in x)} ms", [f"{w}: {m} ms" for w, m, l in x if m > l] + ([] if len(x) == 4 * len(RUNS) * len(SEEDS) else [f"{len(x)} times"])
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
for n, f in enumerate((not_agreed, agreed, before, same, hook, times, checks), 1): condition(n, f)
print("FAILED: " + ", ".join(map(str, failed)) if failed else "ALL HOLD")
