"""Waits for the counted run, fetches its logs once as one zip, and applies every judge once.
  python3 dev/drafts/joint-274/judge.py <folder of count.py> <folder for the logs> [2]
With 2 at the end, after a job was started again (the clause on time limits): the logs of the second attempt are laid over those of the first, and both results stay. The judge of 280 gets both beside each other, as it asks for. A zip that is there already is not fetched again.
Ends with 0 only when every experiment holds."""
import itertools, json, re, subprocess, sys, time, zipfile
from pathlib import Path
REPO = "koenrohrer/self-improve"; BRANCH = "ci/count-274"
def gh(*a): return subprocess.run(["gh", *a], capture_output=True)
def fetch(commit, out, attempt, to):
    run = ""
    for i in range(60):
        run = gh("run", "list", "-R", REPO, "--branch", BRANCH, "--limit", "10", "--json", "databaseId,headSha", "-q", f'[.[]|select(.headSha=="{commit}")|.databaseId][0]').stdout.decode().strip()
        if run.isdigit(): break
        time.sleep(60)
    assert run.isdigit(), "no run of this commit"; (out / "run").write_text(run + "\n")
    for i in range(320):      # four hours
        s = gh("run", "view", run, "-R", REPO, "--json", "status,attempt", "-q", '"\\(.status) \\(.attempt)"').stdout.decode().split()
        if s[:1] == ["completed"] and int(s[1]) >= attempt: break
        time.sleep(45)
    else: sys.exit(f"run {run}, attempt {attempt}: not through after four hours")
    for i in range(2):
        p = gh("api", f"repos/{REPO}/actions/runs/{run}/attempts/{attempt}/logs")
        if p.returncode == 0 and p.stdout[:2] == b"PK": to.write_bytes(p.stdout); return
        time.sleep(30)
    sys.exit(f"run {run}: no logs, {p.stderr.decode()[-300:]}")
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
    """Every job of checks.yml but the experiments' own: its log is there, ends, and has no error. docs may fail over the changelog alone. The same rule as in the experiments' judges; 278 and 279 leave it to this one; 280 has a rule of its own in its condition 11."""
    L = {f.name[:-4]: f.read_text(encoding="utf-8", errors="replace") for f in logs.iterdir()}
    s = (tree / ".github/workflows/checks.yml").read_text(encoding="utf-8").split("\njobs:\n")[1]; names, wrong = [], []
    for job, body in re.findall(r"(?ms)^  ([\w-]+):(.*?)(?=^  [\w-]+:|\Z)", s):
        if re.match(r"e\d", job): continue
        lists = [[x.strip().strip('"') for x in l.split(",")] for l in re.findall(r"(?m)^        \w+: \[(.*?)\]", body)]; names += [f"{job} ({', '.join(c)})" for c in itertools.product(*lists)] if lists else [job]
    for n in names:
        t = L.get(n, ""); bad = [x for x in re.findall(r"(?m)^\S* ?FAIL (.*)", t) if not x.startswith("changelog:")]
        if "Cleaning up orphan processes" not in t: wrong.append(n + ": no whole log")
        elif "##[error]" in t and (n != "docs" or bad or "FAIL changelog:" not in t): wrong.append(n + ": failed")
    return len(names), wrong
def zsh(logs):
    """279: the real runs had zsh too, where the plan says so. Its own judge does not look at that."""
    wrong = []
    for f in sorted(logs.glob("e279-guard (*.txt")):
        shells = [json.loads(l[l.index('{"part"'):])["shells"] for l in f.read_text(encoding="utf-8", errors="replace").splitlines() if '{"part": "really run"' in l]
        if shells != [["bash"] if "windows" in f.name else ["bash", "zsh"]]: wrong.append(f"{f.stem}: {shells}")
    return wrong
def beside(first, again, to):
    """For 280: every first log, and one that is another in the second attempt lies beside it as "<job> again". One of its own jobs is replaced only if it broke before it had printed its counts, as its plan says."""
    to.mkdir()
    for job, b in first.items(): (to / job).write_bytes(b)
    for job, b in again.items():
        if b == first.get(job): continue
        if job.startswith("e280-"):
            if b'{"part": "counts' not in first.get(job, b""): (to / job).write_bytes(b)
        else: (to / (job[:-4] + " again.txt")).write_bytes(b)
    return to
def main():
    tree, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(); attempt = int(sys.argv[3]) if sys.argv[3:] else 1; assert attempt in (1, 2), "started again once, not more"; out.mkdir(parents=True, exist_ok=True)
    commit = subprocess.run(["git", "-c", "core.fsmonitor=false", "rev-parse", "HEAD"], cwd=tree, capture_output=True, check=True).stdout.decode().strip(); pieces = json.loads((tree / "dev/drafts/joint-274/pieces.json").read_text()); logs = out / f"logs-{attempt}"; assert not logs.exists(), f"{logs} is there: each attempt is judged once"
    zips = [out / f"attempt-{i}.zip" for i in range(1, attempt + 1)]
    for i, z in enumerate(zips, 1):
        if not z.exists(): fetch(commit, out, i, z)
    logs.mkdir(); first = unpack(zips[0], logs)
    own = logs
    if attempt == 2:
        again = unpack(zips[1], logs); own = beside(first, again, out / "logs-2-beside"); other = sorted(j for j, b in again.items() if first.get(j) != b); print("other logs in the second attempt: " + (", ".join(j[:-4] for j in other) or "none"))
        for j in other: print(f"  first, {j[:-4]}: " + (" / ".join(re.sub(r"(?m)^\S+Z ", "", x).replace("\n", " ")[:300] for x in re.findall(r"(?m)^\S+Z FAIL .*\n?.*", first.get(j, b"").decode(errors="replace"))[:3]) or "no FAIL line"))      # to be read: only a limit on time in code the change does not touch allows a second attempt
    n, wrong = checks(tree, logs); print(f"jobs of the checks: {n - len(wrong)} of {n}" + (", wrong: " + " | ".join(wrong) if wrong else "")); bad = []
    for e, draft in pieces.items():
        p = subprocess.run([sys.executable, "-I", str(tree / "dev/drafts" / draft / "judge.py"), str(own if e == "280" else logs)], capture_output=True); said = p.stdout.decode(errors="replace") + p.stderr.decode(errors="replace"); extra = zsh(logs) if e == "279" else []
        holds = p.returncode == 0 and said.rstrip().endswith("ALL HOLD") and "condition 1: yes" in said and not (wrong and e in ("278", "279")) and not extra; bad += [] if holds else [e]
        said += "".join(f"condition 3, zsh: NO, {x}\n" for x in extra); (out / f"judge-{e}-{attempt}.txt").write_text(said, encoding="utf-8"); print(f"\n== {e}: {'holds' if holds else 'DOES NOT HOLD'}"); print("\n".join(l[:900] for l in said.rstrip().splitlines()))
    print("\n" + (f"NOT: {', '.join(bad)}" if bad else "every experiment holds")); sys.exit(bool(bad))
if __name__ == "__main__": main()
