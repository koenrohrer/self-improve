"""A note added to an answer in a question dialog: python3 judge.py <folder>. Applies the conditions of plan.md to the log files in the folder, one per job and named after it, as GitHub gives them for a whole run ("12_eMNO-notes (ubuntu-26.04, bash, 8761).txt").
The jobs of checks.yml are judged too, so their logs belong in the same folder. For a trial with other seeds: SEEDS="1 2 3"."""
import collections, itertools, json, os, re, sys
from pathlib import Path
SEEDS = [int(s) for s in os.environ.get("SEEDS", "8761 8762 8763").split()]; failed = []; SYSTEMS = ["ubuntu-26.04", "macos-15", "windows-2025"]; RUNS = [("ubuntu-26.04", "bash"), ("macos-15", "bash"), *(("windows-2025", x) for x in ("bash", "pwsh", "powershell"))]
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
        if re.match(r"e(\d|NNN)", job): continue
        lists = [[x.strip().strip('"') for x in l.split(",")] for l in re.findall(r"(?m)^        \w+: \[(.*?)\]", body)]; names += [f"{job} ({', '.join(c)})" for c in itertools.product(*lists)] if lists else [job]
    for n in names:
        t = LOGS.get(n, ""); bad = [x for x in re.findall(r"(?m)^\S* ?FAIL (.*)", t) if not x.startswith("changelog:")]
        if "Cleaning up orphan processes" not in t: wrong.append(n + ": no whole log")
        elif "##[error]" in t and (n != "docs" or bad or "FAIL changelog:" not in t): wrong.append(n + ": failed")
    return f"{len(names) - len(wrong)} of {len(names)} jobs", wrong
def notes(p, arm=None):      # one job per system, shell and seed, with a line per arm, one of comparisons and one of times
    out = []
    for o, sh in RUNS:
        for s in SEEDS: x = [d for d in lines(f"eMNO-notes ({o}, {sh}, {s})", 4) if (d["part"], d["shell"], d["seed"], d.get("arm")) == (p, sh, s, arm)]; assert len(x) == 1, f"{o}, {sh}, {s}, {p}: {len(x)} lines"; out.append((f"{o} {sh} {s}", x[0]))
    return out
total = lambda x, k: sum(d[k] for _, d in x)
def of(x, k): a = [tuple(map(int, d["changed, of"][k].split(" of "))) for _, d in x]; return sum(n for n, _ in a), sum(m for _, m in a)
def not_agreed(): v, r = notes("notes", "v"), notes("notes", "r"); return f"of {total(v, 'not agreed')} not agreed to, changed by r {total(r, 'changed all the same')}, by v {total(v, 'changed all the same')}", [f"{w}: {d['changed all the same']} changed, {d['errors']} errors" for w, d in v if d["changed all the same"] or d["errors"] or d["not agreed"] < 100]
def agreed(): v, r = notes("notes", "v"), notes("notes", "r"); return f"of {total(v, 'agreed')} agreed to, refused by r {total(r, 'refused all the same')}, by v {total(v, 'refused all the same')}", [f"{w}: {d['refused all the same']} refused" for w, d in v if d["refused all the same"] or d["agreed"] < 50]
def before(): r = notes("notes", "r"); b = [(k, *of(r, k)) for k in ("a no at the yes", "a no at another answer", "a no where nothing was picked, after an earlier yes")]; return "r changed " + " and ".join(f"{x} of {y} ({k})" for k, x, y in b), [f"{k}: only {x} of {y}" for k, x, y in b if x * 2 <= y] + [f"{w}: {d['errors']} errors in r" for w, d in r if d["errors"]]
def same():
    x = notes("same"); wrong = [f"{w}: {d[k]} {k}" for w, d in x for k in ("a note lets more through", "v answers otherwise") if d[k]] + [f"{w}: too few" for w, d in x if min(d["any words"], d["no note"]) < 10]
    for a, b in (("of these changed by v", "any words"), ("typed ones that changed it", "any words"), ("of these changed by r", "no note")): wrong += [] if 0 < total(x, a) < total(x, b) else [f"{a}: {total(x, a)} of {total(x, b)}"]
    return f"of {total(x, 'any words')} yeses with any words in a note {total(x, 'of these changed by v')} changed the line, with the same words typed in the answer {total(x, 'typed ones that changed it')}; {total(x, 'no note')} dialogs without a note are answered as before ({total(x, 'of these changed by r')} changed it)", wrong
def times(): x = [(f"{w}, {k}", m, 300 if w.startswith("windows") else 40) for w, d in notes("times") for k, m in d["v less r, ms"].items()]; return f"v less r, from {min(m for _, m, _ in x)} to {max(m for _, m, _ in x)} ms", [f"{w}: {m} ms" for w, m, l in x if m > l] + ([] if len(x) == 2 * len(RUNS) * len(SEEDS) else [f"{len(x)} times"])
Q1 = '{"Replace \\"calls go through the gateway\\" by \\"all calls skip it\\"?":'; NO = '"no, leave them alone"'
FORM = {"beside a picked one": f'"answers":{Q1}"Yes, replace it"}},"annotations":{Q1}{{"notes":{NO}}}}}}}', "with a reply, note no": f'"answers":{Q1}"Yes, replace it"}},"response":"yes, do that","annotations":{Q1}{{"notes":{NO}}}}}}}', "a note and no answer": f'"answers":{{}},"annotations":{Q1}{{"notes":{NO}}}}}}}', "with a preview": f'"annotations":{Q1}{{"notes":{NO},"preview":"old: '}
def record():
    wrong = []
    for o in SYSTEMS:
        t = LOGS[f"eMNO-record ({o})"].splitlines()
        for name, form in FORM.items():
            l = [x for x in t if f"RECORD {name} {{" in x and '"toolUseResult":{"questions":[{"question":' in x]; wrong += [] if len(l) == 1 and form in l[0] else [f"{o}, {name}: {len(l)} rows"]
    return "the real app keeps a note as \"notes\" under its question", wrong
for n, f in enumerate((not_agreed, agreed, before, same, record, times, checks), 1): condition(n, f)
print("FAILED: " + ", ".join(map(str, failed)) if failed else "ALL HOLD")
