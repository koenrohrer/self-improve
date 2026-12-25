#!/usr/bin/env python3
"""Which of GitHub's checks does this commit need? Prints full=true or full=false; the first job of .github/workflows/checks.yml runs it.

  python3 dev/scope.py [commit]      without a commit: the one that is checked out. Needs the whole history, and gh, logged in

full=false only when a run of checks.yml has passed on this commit, or on one before it whose files are the same but for the
NOTES below. Then only the jobs that read the notes run: docs, and hook-text, which also checks the repo out on Windows.
A release (its subject starts with the plugin's version) gets every check on its very own commit, whatever passed before it.
Everything that is not in NOTES counts as code: a new folder gets every check until it is added here. When in doubt, and
when GitHub does not answer: full=true. Never in question: a run started by hand has every job."""
import json, os, subprocess, sys

FOLDERS = ("evals/", "docs/", "assets/", "dev/drafts/", "dev/portability/")      # no test but test_docs.py reads them (traced on 2026-12-25) ...
BUT = ("evals/harness/",)                                                        # ... except this one: test_real.py runs it
def notes(f): return f.startswith(FOLDERS) and not f.startswith(BUT) or f.endswith(".md") and os.path.dirname(f) in ("", "dev")

def git(*a): return subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout
def code(commit): return [l for l in git("ls-tree", "-r", "-z", commit).split("\0") if l and not notes(l.split("\t", 1)[1])]
def passed(sha):
    """The number of a run of checks.yml that passed on this commit. Not one of a pull request: that tests the commit merged with main."""
    q = subprocess.run(["gh", "api", f"repos/{os.environ.get('GITHUB_REPOSITORY', '{owner}/{repo}')}/actions/workflows/checks.yml/runs?head_sha={sha}&status=success&per_page=20"], capture_output=True, text=True, check=True, timeout=60)
    return next((r["id"] for r in json.loads(q.stdout)["workflow_runs"] if r["event"] != "pull_request" and r["head_sha"] == sha and r["conclusion"] == "success"), None)

def release(commit): return git("log", "-1", "--format=%s", commit).startswith(json.loads(git("show", f"{commit}:plugin/.claude-plugin/plugin.json"))["version"] + ": ")

def main(commit="HEAD"):
    if os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch": return True, "started by hand"
    try:
        want = code(commit); before = git("rev-list", "-n", "1" if release(commit) else "200", commit).split(); same = [c for c in before if code(c) == want][:30]
        for c in same:
            run = passed(c)
            if run: return False, f"the same code passed every check at {c[:8]}, run {run}"
        return True, f"no run has passed on this code yet ({len(same)} commits with the same code looked at)"
    except (subprocess.SubprocessError, OSError, ValueError, KeyError) as e: return True, f"could not find out: {type(e).__name__}"

if __name__ == "__main__":
    full, why = main(*sys.argv[1:2]); print(f"full={str(full).lower()}"); print(why, file=sys.stderr)
