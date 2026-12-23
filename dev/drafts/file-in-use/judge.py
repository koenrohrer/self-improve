"""Experiment 259, second attempt: python3 judge.py <folder>. Applies the conditions of plan.md to the log files in the folder, one per job and named after it, as GitHub gives them for a whole run ("12_e259b pwsh 8611.txt").
The jobs of checks.yml are judged too, so their logs belong in the same folder. For a trial with other seeds: SEEDS="1 2 3"."""
import collections, functools, itertools, json, os, re, statistics, sys
from pathlib import Path
SEEDS = [int(s) for s in os.environ.get("SEEDS", "8611 8612 8613 8614 8615 8616 8617 8618").split()]; failed = []; TIMES = 4; PER = lambda job: 1 + 2 * (TIMES + 3)      # the lines the probe writes for one seed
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
RUNS = [(h, s) for h in ("powershell", "pwsh") for s in SEEDS]; part = lambda p, a, **k: [(f"{h} {s}", line(f"e259b {h} {s}", s, part=p, plugin=a, shell=h, **k)) for h, s in RUNS]
SIX = [f"{f}, {w}" for f in ("note", "history", "log") for w in ("nobody may open it", "others may read it")]
NOT = lambda y: sum(d["saves"] - d["said Saved"] for _, d in y); ALL = lambda y: sum(d["saves"] for _, d in y); SHORT = lambda x, n: [f"{w}: {d['said Saved']} saved, {d['said Saved, not there']} not there" for w, d in x if not d["answers"] == d["said Saved"] == d["saves"] == n or d["said Saved, not there"] or d["died"]]
def saves():
    x, old = ([y for i in range(TIMES) for y in part("saves", a, time=i)] for a in "vr")
    return f"saves that failed in v {NOT(x)} of {ALL(x)}, in r {NOT(old)} of {ALL(old)} (reported)", SHORT(x, 600)
def slow():
    x, old = part("slow", "v"), part("slow", "r"); left = sum(n for _, d in old for k, n in d["said another thing"].items() if k.startswith("Not saved: another session")); return f"with a slow disk failed in v {NOT(x)} of {ALL(x)}, in r {NOT(old)} of {ALL(old)}, {left} of them left out", SHORT(x, 120) + ([] if left else ["r: nobody was left out"])
def lock():
    x, old = part("lock", "v"), part("lock", "r"); two = lambda y: sum(d["two at once"] for _, d in y); n = lambda y: sum(d["taken"] for _, d in y)
    return f"two at once in v {two(x)} of {n(x)}, in r {two(old)} of {n(old)}", [w for w, d in x if d["two at once"] or d["not got in time"] or d["error while taking it"] or not d["taken"]] + [w + ": answers" for w, d in x + old if d["answers"] != 8] + ([] if two(old) else ["r: never two at once"])
def held():
    x = part("held", "v"); c = collections.Counter(); [c.update(d[k]) for _, d in x for k in SIX]; return ", ".join(f"{k} {n}" for k, n in c.items()), [f"{w}, {k}: {a}" for w, d in x for k in SIX for a in d[k] if a.startswith(("SAID", "OLD"))] + [f"{w}, {k}: {sum(d[k].values())} tries" for w, d in x for k in SIX if sum(d[k].values()) != 11]
def let_go(): x = [(f"{w}, {k}", d[k].get("saved, all there", 0)) for w, d in part("held", "v") for k in SIX]; return f"whole saves of 11: {min(n for _, n in x)} to {max(n for _, n in x)}", [f"{w}: {n}" for w, n in x if n < 4]
condition(1, saves); condition(2, lock); condition(3, held); condition(4, let_go); condition(5, checks); condition(6, slow)
print("FAILED: " + ", ".join(map(str, failed)) if failed else "ALL HOLD")
