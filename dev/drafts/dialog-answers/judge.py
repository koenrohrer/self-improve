"""Item 6, each answer of a dialog belongs to its question: python3 judge.py <folder>. Applies the conditions of plan.md to the log files in the folder, one per job and named after it, as GitHub gives them for a whole run ("12_e6-dialogs (ubuntu-26.04, 8721).txt").
The jobs of checks.yml are judged too, so their logs belong in the same folder. For a trial with other seeds: SEEDS="1 2 3"."""
import collections, itertools, json, os, re, sys
from pathlib import Path
SEEDS = [int(s) for s in os.environ.get("SEEDS", "8724 8725 8726").split()]; failed = []; SYSTEMS = ["ubuntu-26.04", "macos-15", "windows-2025"]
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
def dialogs(arm, p="dialogs"):      # a line per arm, and one with the times, per shell
    out = []
    for o in SYSTEMS:
        for s in SEEDS:
            win = o.startswith("windows"); x = lines(f"e275-dialogs ({o}, {s})", 9 if win else 3)
            for sh in ("bash", "pwsh", "powershell") if win else ("bash",): y = [d for d in x if (d["part"], d["shell"], d["seed"], d.get("arm")) == (p, sh, s, arm)]; assert len(y) == 1, f"{o}, {s}, {sh}, {arm}: {len(y)} lines"; out.append((f"{o} {s} {sh}", y[0]))
    return out
total = lambda x, k: sum(d[k] for _, d in x); NO_ELSE = "agreed, with a no to another saved note"; YES_ELSE = ("no answer to it, with a yes to another", "left open, with a yes to another")
def of(x, k): a = [tuple(map(int, d["changed, of"][k].split(" of "))) for _, d in x]; return sum(n for n, _ in a), sum(m for _, m in a)
def not_agreed(): v, r = dialogs("v"), dialogs("r"); return f"of {total(v, 'not agreed')} not agreed to, changed by r {total(r, 'changed all the same')}, by v {total(v, 'changed all the same')}", [f"{w}: {d['changed all the same']} changed, {d['errors']} errors" for w, d in v if d["changed all the same"] or d["errors"] or d["not agreed"] < 100]
def agreed(): v, r = dialogs("v"), dialogs("r"); return f"of {total(v, 'agreed')} agreed to, refused by r {total(r, 'refused all the same')}, by v {total(v, 'refused all the same')}", [f"{w}: {d['refused all the same']} refused" for w, d in v if d["refused all the same"] or d["agreed"] < 50]
def before(): r = dialogs("r"); a, n = of(r, NO_ELSE); b = [of(r, k) for k in YES_ELSE]; return f"r changed {a} of {n} beside a no to another saved note, and {' and '.join(f'{x} of {y}' for x, y in b)} where only another question got a yes", ([] if a * 2 < n else ["r did not refuse the first"]) + [f"r did not change the others: {x} of {y}" for x, y in b if x * 2 < y] + [f"{w}: {d['errors']} errors in r" for w, d in r if d["errors"]]
def times(): x = [(w, d["v less r, ms"]["agreed"], 300 if w.startswith("windows") else 40) for w, d in dialogs(None, "times")]; return "a save after a dialog, v less r: " + ", ".join(f"{w} {m} ms" for w, m, _ in x), [f"{w}: {m} ms" for w, m, l in x if m > l]
FORM = {"answers": '"answers":{"Replace \\"calls go through the gateway\\" by \\"all calls skip it\\"?":"Yes, replace it",', "terminal, picked": '"answers":{"Replace \\"calls go through the gateway\\" by \\"all calls skip it\\"?":"Yes, replace it",', "only some": '"answers":{"Remove the note about Fridays?":"No"}'}
def record():
    wrong = []
    for o in SYSTEMS:
        t = LOGS[f"e275-record ({o})"].splitlines()
        for name, form in FORM.items():
            if name.startswith("terminal") and o.startswith("windows"): continue
            l = [x for x in t if f"RECORD {name} {{" in x]; wrong += [] if len(l) == 1 and '"toolUseResult":{"questions":[{"question":' in l[0] and form in l[0] else [f"{o}, {name}: {len(l)} rows"]
    return "the real app keeps each answer under its question", wrong
for n, f in enumerate((not_agreed, agreed, before, record, times, checks), 1): condition(n, f)
print("FAILED: " + ", ".join(map(str, failed)) if failed else "ALL HOLD")
