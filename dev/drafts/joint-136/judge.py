"""Waits for the run, fetches its logs once as one zip, puts each under its job's name, and applies every judge once, with the seeds of the run.
  python3 dev/drafts/joint-136/judge.py <folder of count.py> <folder for the logs> [2]
With 2 at the end, after failed jobs were started again (the clause on time limits): the logs of the second attempt are laid over those of the first, and both results stay. A zip that is there already is not fetched again.
Each judge gets the same folder: <job name>.txt for every job, and jobs.json (gh run view RUN --json jobs). Ends with 0 only when every experiment holds."""
import itertools, json, os, re, subprocess, sys, time, zipfile
from pathlib import Path
REPO = "koenrohrer/self-improve"
def gh(*a): return subprocess.run(["gh", *a], capture_output=True)
def fetch(commit, branch, out, attempt):
    """The run of this commit, waited for: its logs as attempt-N.zip, how each job ended as jobs-N.json."""
    run = ""
    for i in range(20):
        run = gh("run", "list", "-R", REPO, "--branch", branch, "--limit", "10", "--json", "databaseId,headSha", "-q", f'[.[]|select(.headSha=="{commit}")|.databaseId][0]').stdout.decode().strip()
        if run.isdigit(): break
        time.sleep(30)
    assert run.isdigit(), "no run of this commit"; (out / "run").write_text(run + "\n")
    for i in range(320):      # four hours
        s = gh("run", "view", run, "-R", REPO, "--json", "status,attempt", "-q", '"\\(.status) \\(.attempt)"').stdout.decode().split()
        if s[:1] == ["completed"] and int(s[1]) >= attempt: break
        time.sleep(45)
    else: sys.exit(f"run {run}, attempt {attempt}: not through after four hours")
    for i in range(3):
        p = gh("api", f"repos/{REPO}/actions/runs/{run}/attempts/{attempt}/logs"); q = gh("run", "view", run, "-R", REPO, "--attempt", str(attempt), "--json", "jobs")
        if p.returncode == 0 and p.stdout[:2] == b"PK" and q.returncode == 0: (out / f"jobs-{attempt}.json").write_bytes(q.stdout); (out / f"attempt-{attempt}.zip").write_bytes(p.stdout); return
        time.sleep(30)
    sys.exit(f"run {run}: no logs, {(p.stderr + q.stderr).decode()[-300:]}")
def unpack(z, to):
    """One file per job, without the number in front, so that a second attempt replaces the first."""
    names = {}
    with zipfile.ZipFile(z) as f:
        for n in f.namelist():
            if "/" in n or not n.endswith(".txt"): continue
            job = re.sub(r"^-?\d+_", "", n); assert job not in names, f"two logs of {job}"; names[job] = f.read(n)
    for job, b in names.items(): (to / job).write_bytes(b)
    return names
def checks(tree, logs):
    """Every job of checks.yml but the experiments' own: its log is there, ends, and has no error. docs may fail over the changelog alone. The same rule as in the judges of 288 and 289."""
    L = {f.stem: f.read_text(encoding="utf-8", errors="replace") for f in logs.glob("*.txt")}
    s = (tree / ".github/workflows/checks.yml").read_text(encoding="utf-8").split("\njobs:\n")[1]; names, wrong = [], []
    for job, body in re.findall(r"(?ms)^  ([\w-]+):(.*?)(?=^  [\w-]+:|\Z)", s):
        if re.match(r"e\d", job): continue
        lists = [[x.strip().strip('"') for x in l.split(",")] for l in re.findall(r"(?m)^        \w+: \[(.*?)\]", body)]; names += [f"{job} ({', '.join(c)})" for c in itertools.product(*lists)] if lists else [job]
    for n in names:
        t = L.get(n, ""); bad = [x for x in re.findall(r"(?m)^\S* ?FAIL (.*)", t) if not x.startswith("changelog:")]
        if "Cleaning up orphan processes" not in t: wrong.append(n + ": no whole log")
        elif "##[error]" in t and (n != "docs" or bad or "FAIL changelog:" not in t): wrong.append(n + ": failed")
    return names, wrong
def main():
    tree, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(); attempt = int(sys.argv[3]) if sys.argv[3:] else 1; assert attempt in (1, 2), "started again once, not more"; out.mkdir(parents=True, exist_ok=True)
    commit = subprocess.run(["git", "-c", "core.fsmonitor=false", "rev-parse", "HEAD"], cwd=tree, capture_output=True, check=True).stdout.decode().strip(); run = json.loads((tree / "dev/drafts/joint-136/pieces.json").read_text(encoding="utf-8")); logs = out / f"logs-{attempt}"; assert not logs.exists(), f"{logs} is there: each attempt is judged once"
    for i in range(1, attempt + 1):
        if not (out / f"attempt-{i}.zip").exists(): fetch(commit, run["branch"], out, i)
    logs.mkdir(); first = unpack(out / "attempt-1.zip", logs)
    if attempt == 2:
        again = unpack(out / "attempt-2.zip", logs); other = sorted(j for j, b in again.items() if first.get(j) != b); print("other logs in the second attempt: " + (", ".join(j[:-4] for j in other) or "none"))
        for j in other: print(f"  first, {j[:-4]}: " + (" / ".join(re.sub(r"(?m)^\S+Z ", "", x).replace("\n", " ")[:300] for x in re.findall(r"(?m)^\S+Z FAIL .*\n?.*", first.get(j, b"").decode(errors="replace"))[:3]) or "no FAIL line"))      # to be read: only a limit on time in code the change does not touch allows a second attempt
        names = checks(tree, logs)[0]; own = [j[:-4] for j in other if j[:-4] not in names]
        if own: sys.exit("NOT: the experiments' own jobs get no second go: " + ", ".join(own))
    (logs / "jobs.json").write_bytes((out / f"jobs-{attempt}.json").read_bytes())
    names, wrong = checks(tree, logs); n = len(names); print(f"{run['kind']}, jobs of the checks: {n - len(wrong)} of {n}" + (", wrong: " + " | ".join(wrong) if wrong else "")); bad = []
    for e, p in run["pieces"].items():
        q = subprocess.run([sys.executable, "-I", str(tree / "dev/drafts" / p["draft"] / "judge.py"), str(logs), *p["args"]], capture_output=True, env={**{k: v for k, v in os.environ.items() if k != "SEEDS"}, **({} if run["kind"] == "count" else {"SEEDS": p["seeds"]}), **p["env"]}); said = q.stdout.decode(errors="replace") + q.stderr.decode(errors="replace")
        holds = q.returncode == 0 and said.rstrip().endswith("\n" + p.get("ends", "ALL HOLD")) and "condition " in said and ": NO" not in said and not wrong; bad += [] if holds else [e]
        (out / f"judge-{e}-{attempt}.txt").write_text(said, encoding="utf-8"); print(f"\n== {e}, seeds {p['seeds']}: {'holds' if holds else 'DOES NOT HOLD'}"); print("\n".join(l[:900] for l in said.rstrip().splitlines()))
    print("\n" + (f"NOT: {', '.join(bad)}" if bad else "every experiment holds")); sys.exit(bool(bad))
if __name__ == "__main__": main()
