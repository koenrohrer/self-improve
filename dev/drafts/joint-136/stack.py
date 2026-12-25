"""Builds the stack and the "stack without one change" that some experiments need as r. Nothing is pushed.
  python3 dev/drafts/joint-136/stack.py <new folder> [commit ...]      the commits: more changes that need no such r, besides OTHERS; each comes in by its own merge
BASE holds 288 and 289. LOCK is the faster lock: it belongs to those two, is picked right behind OTHERS, with the check of a file in use (70a5c3be, no plugin code), and so is in every r, that of 294 too, which was made on it. OTHERS and the commits given come on top of it. ALONE and PICKED are the changes that some condition compares with the stack without them: each r is BASE, those and all of ALONE and PICKED but that one. ALONE come in by a merge. PICKED were made on the finished stack, so a merge would bring all the others along: of them only the commits named are taken over. AFTER are later repairs of one of ALONE, made on the finished stack too: they come in with it and stay out with it. V is the merge of these r, so each r is an ancestor of V.
Last this branch comes in, for main, the plans and these scripts. The conflicts that resolve.py knows are solved; at any other it stops, with the worktree as it is.
Then: write V and the r it prints into count.py and the plans, and run the checks."""
import re, subprocess, sys
from pathlib import Path
BASE = "cb01a6ba"; OTHERS = ["31c0b911"]; ALONE = {287: "a8accddb", 291: "49fdef7d", 292: "ccc3de99"}; LOCK = ["793c9276", "c17e73b4", "70a5c3be"]; PICKED = {293: ["56e33f97", "8f4f0cad"], 294: ["6e52603c", "559e8942", "cdb86a47", "7175740e"], 298: ["bfa094b8", "432c3f6e", "36e7cc19"]}; AFTER = {292: ["5b59d9c3"]}      # 31c0b911: 290, the secret checks, with their repair
HERE = Path(__file__).resolve().parent
def git(*a, at, ok=(0,)):
    p = subprocess.run(["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", *a], cwd=at, capture_output=True); assert p.returncode in ok, (a, (p.stdout + p.stderr).decode()[-600:]); return p.stdout.decode().strip()
def pick(to, commits, why):
    for c in commits: git("cherry-pick", "--no-commit", c, at=to, ok=(0, 1)); solve(to, c)
    return commit(to, why)
def merge(to, commit_, why):
    git("merge", "--no-ff", "--no-commit", commit_, at=to, ok=(0, 1)); solve(to, commit_); return commit(to, why)
def bring(to, n, why):
    c = merge(to, ALONE[n], why) if n in ALONE else pick(to, PICKED[n], why); return pick(to, AFTER[n], f"{why}, repaired") if n in AFTER else c
def commit(to, why): git("commit", "-qm", why, "-m", "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>", at=to); return git("rev-parse", "--short=8", "HEAD", at=to)
def solve(to, commit):
    open_ = git("diff", "--name-only", "--diff-filter=U", at=to).split()
    if open_:
        p = subprocess.run([sys.executable, "-I", str(HERE / "resolve.py")], cwd=to, capture_output=True); print(f"  conflict with {commit}: {' '.join(open_)}, {p.stdout.decode().strip()}")
        assert set(open_) <= {"plugin/hooks/win/si.ps1", "docs/limits.md", "dev/test_secret_guard.py"} and p.returncode == 0, f"solve it by hand in {to}: {p.stderr.decode()[-300:]}"; git("add", "--", *open_, at=to)
def main():
    to = Path(sys.argv[1]).resolve(); assert not to.exists(), f"{to} is there already"; top = git("rev-parse", "HEAD", at=HERE); assert not git("status", "--porcelain", "--untracked-files=no", at=HERE), "commit first"
    git("worktree", "add", "-q", "--detach", str(to), BASE, at=HERE); base = BASE; r = {}
    for c in [*OTHERS, *sys.argv[2:]]: base = merge(to, c, f"Stack for 0.2.136: {git('log', '-1', '--format=%s', c, at=to)}")
    base = pick(to, LOCK, "Stack for 0.2.136: the faster lock, for experiments 288 and 289")
    for n in [*ALONE, *PICKED]:
        git("checkout", "-q", "--detach", base, at=to)
        for m in [*ALONE, *PICKED]:
            if m != n: r[n] = bring(to, m, f"Stack for 0.2.136 without {n}: experiment {m} comes in")
    git("checkout", "-q", "--detach", r[next(iter(r))], at=to)
    for x in list(r.values())[1:]: v = merge(to, x, "Stack for 0.2.136: every change")
    for n in r:      # another order gives the same plugin and the same texts, but for the order of the points in limits.md
        git("checkout", "-q", "--detach", r[n], at=to); w = bring(to, n, "to compare"); other = git("diff", "--name-only", v, w, at=to).split(); points = lambda c: sorted(git("show", f"{c}:docs/limits.md", at=to).splitlines())
        assert not other or other == ["docs/limits.md"] and points(v) == points(w), f"with {n} last the stack is another one: {other}"
    git("checkout", "-q", "--detach", v, at=to)
    head = merge(to, top, "Stack for 0.2.136: main, the plans and the scripts of the joint run")
    assert git("rev-parse", f"{v}:plugin", at=to) == git("rev-parse", f"{head}:plugin", at=to), "the last merge changed the plugin"
    print(f"V = {v}; HEAD of {to} is {head}")
    for n, x in r.items(): print(f"r of {n} = {x}; differs from V in: " + " ".join(git("diff", "--name-only", "--no-renames", x, v, "--", "plugin", at=to).split()))
if __name__ == "__main__": main()
