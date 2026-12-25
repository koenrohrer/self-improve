#!/usr/bin/env python3
"""Wait for GitHub's checks and stop at the first one that fails, with its FAIL lines, instead of waiting for the whole run.

  python3 dev/ci.py              the run of the commit that is checked out (push it first)
  python3 dev/ci.py 51724087899  this run
  ... --all                      wait for every job, also after a failure

Exit code: 0 all passed, 1 a job failed, 2 no answer (no run, cancelled, or GitHub cannot be reached). Reads only; needs gh, logged in.
A run takes longer than a command in a session may, so start it in the background there."""
import json, os, re, subprocess, sys, time

EVERY = float(os.environ.get("CI_EVERY", "20"))      # seconds between two questions: 180 an hour, of the 5,000 GitHub allows
DONE = ("success", "skipped", "neutral")
def gh(*a):
    q = subprocess.run(["gh", "api", *a], capture_output=True, text=True, errors="replace")
    return q.stdout if q.returncode == 0 else None
def ask(path):
    """GitHub's answer; after ten in a row that do not come, the end."""
    for n in range(10):
        out = gh(path)
        if out is not None: return json.loads(out)
        time.sleep(EVERY * min(n + 1, 3))
    print("GitHub does not answer: gh api " + path); sys.exit(2)
def find(sha):
    for _ in range(9):
        runs = ask(f"repos/{{owner}}/{{repo}}/actions/runs?head_sha={sha}&per_page=1")["workflow_runs"]
        if runs: return runs[0]["id"]
        time.sleep(EVERY)
    print(f"no run for {sha[:8]}: is it pushed, to main, to ci/... or in a pull request?"); sys.exit(2)
def jobs(run):
    out = []; page = 1
    while True:
        a = ask(f"repos/{{owner}}/{{repo}}/actions/runs/{run}/jobs?per_page=100&page={page}"); out += a["jobs"]; page += 1
        if len(out) >= a["total_count"] or not a["jobs"]: return out
def why(job):
    log = [re.sub(r"^\S+Z ", "", l) for l in (gh(f"repos/{{owner}}/{{repo}}/actions/jobs/{job['id']}/logs") or "").split("\n")]
    at = [i for i, l in enumerate(log) if l.startswith("FAIL")][:5]
    return [l[:300] for i in at for l in log[i:i + 2]] or [l[:300] for l in log if "##[error]" in l][:5] or ["its log cannot be read yet"]

def main(a):
    whole = "--all" in a; a = [x for x in a if x != "--all"]
    if len(a) > 1 or a and not a[0].isdigit(): print(__doc__); return 2
    run = a[0] if a else find(subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()); t0 = time.time(); told = set()
    while True:
        over = ask(f"repos/{{owner}}/{{repo}}/actions/runs/{run}"); all_ = jobs(run)      # the run first: when it is over, the jobs asked for after it are too
        bad = [j for j in all_ if j["status"] == "completed" and j["conclusion"] not in (*DONE, "cancelled")]; left = sum(j["status"] != "completed" for j in all_)
        for j in bad:
            if j["id"] not in told: told.add(j["id"]); print(f"FAILED {j['name']}\n     " + "\n     ".join(why(j)), flush=True)
        if over["status"] == "completed" or bad and not whole:
            good = sum(j["conclusion"] in DONE for j in all_); no = sum(j["conclusion"] == "skipped" for j in all_); print(f"run {run}: {good - no} passed, {len(bad)} failed, {left} not finished{f', {no} not needed: the same code passed them before' if no else ''}, after {time.time() - t0:.0f} s of waiting")
            if bad: return 1
            if over["conclusion"] == "success": return 0
            print("the run ended as: " + str(over["conclusion"])); return 2
        time.sleep(EVERY)

if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
